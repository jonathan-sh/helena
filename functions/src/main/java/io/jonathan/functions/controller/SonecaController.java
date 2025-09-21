package io.jonathan.functions.controller;

import io.jonathan.functions.entity.Soneca;
import io.jonathan.functions.service.SonecaService;
import io.swagger.v3.oas.annotations.Operation;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/soneca")
public class SonecaController {

    @Autowired
    private SonecaService sonecaService;

    @GetMapping("/get-all")
    @Operation(description = "To get all sonecas")
    public List<Soneca> toGetAllSonecas() {
        return sonecaService.findAll();
    }

    @GetMapping("/start")
    @Operation(description = "To register a new soneca")
    public Optional<Soneca> toRegisterNewSoneca() {
        return sonecaService.start();
    }

    @GetMapping("/finish")
    @Operation(description = "To register the end of a soneca")
    public Optional<Soneca> toRegisterEndOfSoneca() {
        return sonecaService.finish();
    }
}
