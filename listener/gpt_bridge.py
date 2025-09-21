import requests
import json
import yaml
import os
from openai import OpenAI

# =========================
# ===== CONFIGURAÇÕES =====
# =========================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "coloque_sua_api_key_aqui")
SWAGGER_URL = "http://localhost:4212/helena/v3/api-docs"
API_BASE_URL = "http://localhost:4212/helena"
ASSISTANT_INTRO = (
    "Você é um assistente que vai me ajudar com os cuidados da minha sobrinha Helena. "
    "Iremos fazer alguns registros e consultas."
)

client = OpenAI(api_key=OPENAI_API_KEY)


# =========================
# ===== SWAGGER CLIENT =====
# =========================
class SwaggerClient:
    def __init__(self, swagger_url: str, api_base_url: str):
        self.swagger_url = swagger_url
        self.api_base_url = api_base_url
        self.spec = self._fetch_spec()
        self.functions = self._swagger_to_functions() if self.spec else []

    def _fetch_spec(self):
        try:
            resp = requests.get(self.swagger_url)
            resp.raise_for_status()
            try:
                return resp.json()
            except json.JSONDecodeError:
                return yaml.safe_load(resp.text)
        except Exception as e:
            print("❌ Erro ao carregar Swagger:", e)
            return None

    def _swagger_to_functions(self):
        functions = []
        for path, methods in self.spec.get("paths", {}).items():
            for method, details in methods.items():
                func_name = details.get(
                    "operationId", f"{method}_{path.strip('/').replace('/', '_')}"
                )
                description = details.get("summary", "Função gerada do Swagger")

                params_schema = {"type": "object", "properties": {}, "required": []}
                for param in details.get("parameters", []):
                    name = param["name"]
                    param_type = param.get("schema", {}).get("type", "string")
                    desc = param.get("description", "")
                    params_schema["properties"][name] = {"type": param_type, "description": desc}
                    if param.get("required", False):
                        params_schema["required"].append(name)

                functions.append({
                    "name": func_name,
                    "description": description,
                    "parameters": params_schema
                })
        return functions

    def dispatch(self, function_call: dict):
        """Executa a chamada real para a API Java baseada no function_call do GPT"""
        name = function_call["name"]
        args = json.loads(function_call["arguments"])

        for path, methods in self.spec["paths"].items():
            for method, details in methods.items():
                if details.get("operationId") == name:
                    url = f"{self.api_base_url}{path}"
                    method_lower = method.lower()
                    if method_lower == "get":
                        resp = requests.get(url, params=args)
                    elif method_lower in ("post", "put"):
                        resp = requests.request(method_lower, url, json=args)
                    elif method_lower == "delete":
                        resp = requests.delete(url, params=args)
                    else:
                        raise ValueError(f"Método HTTP {method} não suportado")
                    resp.raise_for_status()
                    return resp.json()
        raise ValueError(f"Função {name} não encontrada no Swagger")


# =========================
# ===== INSTÂNCIA GLOBAL ==
# =========================
swagger = SwaggerClient(SWAGGER_URL, API_BASE_URL)


# =========================
# ===== GPT HELPERS =======
# =========================
def ask(user_question: str):
    if not swagger.spec:
        return "❌ Não foi possível carregar a especificação Swagger."

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": ASSISTANT_INTRO},
            {"role": "user", "content": user_question}
        ],
        functions=swagger.functions,
        function_call="auto",
    )

    msg = response.choices[0].message

    if msg.function_call:
        function_call = {
            "name": msg.function_call.name,
            "arguments": msg.function_call.arguments,
        }
        print("➡️ GPT quer chamar:", function_call)

        result = swagger.dispatch(function_call)

        followup = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": user_question},
                {"role": "assistant", "content": None, "function_call": function_call},
                {"role": "function", "name": function_call["name"], "content": json.dumps(result)},
            ],
        )

        print("✅ Resposta final do GPT:", followup.choices[0].message.content)
        return followup.choices[0].message.content

    print("Resposta direta do GPT:", msg.content)
    return msg.content


def generate_audio(text: str, filename: str):
    dir_path = os.path.dirname(filename)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)
    try:
        response = client.audio.speech.create(
            model="gpt-4o-mini-tts",
            voice="alloy",
            input=text
        )
        with open(filename, "wb") as f:
            f.write(response.read())
    except Exception as e:
        print("❌ Erro ao gerar áudio:", e)
        return None
    return filename
