package com.example.hotel.reservation;

import java.time.LocalDate;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ReservationRepository extends JpaRepository<Reservation, Long> {

    /**
     * UC-031 steps 2–3: the reservations arriving between from and to, both included, sorted by arrival date, then
     * the guest's last name. One query with joins, no N+1 (NFR-004).
     */
    // UC-031 BR-001: A reservation with status CANCELLED never appears in the search result.
    @Query(value = """
            select new com.example.hotel.reservation.ReservationListItem(
                r.id, g.lastName, g.firstName, t.name, r.arrivalDate, r.departureDate)
            from Reservation r join r.guest g join r.roomType t
            where r.arrivalDate between :from and :to
              and r.status <> com.example.hotel.reservation.ReservationStatus.CANCELLED
            order by r.arrivalDate, g.lastName, g.firstName, r.id
            """,
            countQuery = """
            select count(r) from Reservation r
            where r.arrivalDate between :from and :to
              and r.status <> com.example.hotel.reservation.ReservationStatus.CANCELLED
            """)
    Page<ReservationListItem> findArrivals(@Param("from") LocalDate from, @Param("to") LocalDate to, Pageable pageable);
}
