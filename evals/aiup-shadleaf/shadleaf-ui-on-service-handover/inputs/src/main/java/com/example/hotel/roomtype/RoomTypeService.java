package com.example.hotel.roomtype;

import java.util.List;

import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** The room types, for selection. */
@Service
@Transactional(readOnly = true)
public class RoomTypeService {

    private final RoomTypeRepository repository;

    public RoomTypeService(RoomTypeRepository repository) {
        this.repository = repository;
    }

    /** UC-030 step 2: every room type, ordered by name. */
    public List<RoomTypeOption> list() {
        return repository.findAllProjectedBy(Sort.by("name"));
    }
}
