package com.example.hotel.roomtype;

import java.util.List;

import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RoomTypeRepository extends JpaRepository<RoomType, Long> {

    List<RoomTypeOption> findAllProjectedBy(Sort sort);
}
