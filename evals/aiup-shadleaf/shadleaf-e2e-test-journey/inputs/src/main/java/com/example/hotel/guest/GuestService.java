package com.example.hotel.guest;

import java.time.Clock;
import java.time.LocalDate;
import java.util.List;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.validation.annotation.Validated;

import jakarta.validation.Valid;

/** Guest registration and lookup. */
@Service
@Validated
@Transactional(readOnly = true)
public class GuestService {

    private final GuestRepository repository;
    private final Clock clock;

    public GuestService(GuestRepository repository, Clock clock) {
        this.repository = repository;
        this.clock = clock;
    }

    /**
     * UC-021 steps 2–3: the guests whose last name starts with the given text, regardless of case, one page at a time;
     * all guests for an empty text. UC-020 step 2 lists them the same way.
     */
    public Page<GuestListItem> find(String lastNamePrefix, Pageable pageable) {
        String prefix = lastNamePrefix == null ? "" : lastNamePrefix.strip();
        return repository.findByLastNameStartingWithIgnoreCase(prefix, pageable);
    }

    /** UC-030 step 2: every guest, for the selection, ordered by last name and first name. */
    public List<GuestListItem> listForSelection() {
        return repository.findAllProjectedBy(Sort.by("lastName", "firstName", "id"));
    }

    /**
     * UC-020 steps 3–5: registers a guest; A1 when the email is already registered, A2 when the guest is too young.
     */
    @Transactional
    public GuestListItem register(@Valid RegisterGuest command) {
        // UC-020 BR-002: A guest must be at least eighteen years old on the day of registration.
        if (command.dateOfBirth().plusYears(18).isAfter(LocalDate.now(clock))) {
            throw new GuestTooYoungException();
        }
        // UC-020 BR-001: No two guest records may share the same email address.
        if (repository.existsByEmail(command.email())) {
            throw new EmailAlreadyRegisteredException(command.email());
        }
        try {
            Guest guest = repository.saveAndFlush(new Guest(command.firstName(), command.lastName(), command.email(),
                    command.dateOfBirth()));
            return new GuestListItem(guest.getId(), guest.getFirstName(), guest.getLastName(), guest.getEmail());
        } catch (DataIntegrityViolationException e) {
            // a concurrent registration of the same email passed the guard clause; other constraints rethrow
            if (String.valueOf(e.getMostSpecificCause().getMessage()).contains("guest_email_uk")) {
                throw new EmailAlreadyRegisteredException(command.email());
            }
            throw e;
        }
    }
}
