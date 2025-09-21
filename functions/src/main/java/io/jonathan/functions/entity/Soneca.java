package io.jonathan.functions.entity;

import io.jonathan.functions.dto.SonecaStatus;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.time.Duration;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.List;

import static java.time.LocalDateTime.now;

@Entity
@Table(name = "soneca")
public class Soneca {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "id", updatable = false)
    public Long id;
    @Column(name = "status", nullable = false)
    public String status;
    @Column(name = "startDateTime", nullable = false)
    public LocalDateTime startDateTime;
    @Column(name = "endDateTime")
    public LocalDateTime endDateTime;
    @Column(name = "duration")
    public LocalTime duration;

    public Soneca() {

    }

    public static Soneca start() {
        var soneca = new Soneca();
        soneca.startDateTime = now();
        soneca.status = SonecaStatus.STARTED.name();
        return soneca;
    }

    public  Soneca finish() {
        this.endDateTime = now();
        this.status = SonecaStatus.FINISHED.id();
        this.duration = getDuration();
        return this;
    }

    public LocalTime getDuration() {
        if(this.duration!=null) return this.duration;
        return calculateDuration(endDateTime);
    }

    private LocalTime calculateDuration(LocalDateTime input) {
        if(input==null) input = now();
        var d = Duration.between(startDateTime, input);
        return LocalTime.of((int) d.toHours(), d.toMinutesPart(), d.toSecondsPart());
    }
}
