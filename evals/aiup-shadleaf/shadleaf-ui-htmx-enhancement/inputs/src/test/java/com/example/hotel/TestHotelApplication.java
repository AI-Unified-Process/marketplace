package com.example.hotel;

import org.springframework.boot.SpringApplication;

/** `mvn spring-boot:test-run`: the application with PostgreSQL in Testcontainers and the test data. */
public class TestHotelApplication {

    public static void main(String[] args) {
        SpringApplication.from(HotelApplication::main).with(TestcontainersConfiguration.class).run(args);
    }
}
