package io.jonathan.functions.repository;


import io.jonathan.functions.entity.Soneca;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface SonecaRepository extends JpaRepository<Soneca, Long> {

    public Optional<List<Soneca>> findAllByStatus(String status);
}