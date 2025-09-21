package io.jonathan.functions.service;

import io.jonathan.functions.dto.SonecaStatus;
import io.jonathan.functions.entity.Soneca;
import io.jonathan.functions.repository.SonecaRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalTime;
import java.util.List;
import java.util.Optional;

import static java.time.LocalDateTime.now;

@Service
public class SonecaService {

    @Autowired
    private SonecaRepository sonecaRepository;

    public Optional<Soneca> start() {
        var found = sonecaRepository.findAllByStatus(SonecaStatus.STARTED.id());
        if(found.isPresent() && !found.get().isEmpty()) return Optional.empty();

        var started = Soneca.start();
        var created = sonecaRepository.save(started);
        return Optional.of(created);
    }

    public Optional<Soneca> finish() {
        var found = sonecaRepository.findAllByStatus(SonecaStatus.STARTED.id());
        if(found.isEmpty() || found.get().isEmpty()) return Optional.empty();
        var finished = found.get().getFirst().finish();
        var created = sonecaRepository.save(finished);
        return Optional.of(created);
    }

    public List<Soneca> findAll() {
        return sonecaRepository.findAll();
    }
}
