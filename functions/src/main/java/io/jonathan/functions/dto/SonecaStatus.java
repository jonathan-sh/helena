package io.jonathan.functions.dto;

public enum SonecaStatus {
    STARTED,
    FINISHED;

    public String id() {
        return this.name().toUpperCase();
    }
}
