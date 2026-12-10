package com.example.hotel.guest;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface GuestRepository extends JpaRepository<Guest, Long> {

    // UC-021 BR-001: The search matches last names regardless of upper and lower case.
    Page<GuestListItem> findByLastNameStartingWithIgnoreCase(String lastNamePrefix, Pageable pageable);

    List<GuestListItem> findAllProjectedBy(Sort sort);

    boolean existsByEmail(String email);
}
