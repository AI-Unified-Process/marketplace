package com.example.library.catalog;

import java.util.List;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
public class TitleRepository {

    private final JdbcClient jdbcClient;

    public TitleRepository(JdbcClient jdbcClient) {
        this.jdbcClient = jdbcClient;
    }

    public List<Title> findAll() {
        return jdbcClient.sql("SELECT id, name, author FROM title ORDER BY name").query(Title.class).list();
    }
}
