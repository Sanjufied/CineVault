package com.cinevault.backend;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import io.restassured.response.Response;
import java.util.List;
import org.junit.jupiter.api.Test;

class PeopleContractTest extends ContractTestBase {

    @Test
    void personDetail() {
        Response response = get("/people/nm0000138");
        response.then().statusCode(200);
        assertEquals("nm0000138", response.jsonPath().getString("nconst"));
        assertEquals("Leonardo DiCaprio", response.jsonPath().getString("primaryName"));
        assertEquals(1974, response.jsonPath().getInt("birthYear"));
        assertNull(response.jsonPath().get("deathYear"));
        assertEquals(List.of("actor", "producer"), response.jsonPath().getList("primaryProfessions"));
        assertEquals(1, response.jsonPath().getList("filmography").size());
        assertEquals("tt1375666", response.jsonPath().getString("filmography[0].tconst"));
        assertEquals("Inception", response.jsonPath().getString("filmography[0].primaryTitle"));
        assertEquals(2010, response.jsonPath().getInt("filmography[0].startYear"));
        assertEquals("actor", response.jsonPath().getString("filmography[0].category"));
        assertEquals(List.of("Cobb"), response.jsonPath().getList("filmography[0].characters"));
        assertNear(8.8, response.jsonPath().getDouble("filmography[0].averageRating"));
    }

    @Test
    void filmographySort() {
        Response byRating = get("/people/nm0634240");
        byRating.then().statusCode(200);
        assertEquals(List.of("tt0468569", "tt1375666", "tt1375666"), byRating.jsonPath().getList("filmography.tconst"));
        assertEquals(List.of("director", "writer", "director"), byRating.jsonPath().getList("filmography.category"));
        assertEquals(List.of("writer", "director", "producer"), byRating.jsonPath().getList("primaryProfessions"));
        assertEquals(List.of(), byRating.jsonPath().getList("filmography[1].characters"));

        Response byYear = get("/people/nm0634240", "sort", "year");
        assertEquals(List.of("tt1375666", "tt1375666", "tt0468569"), byYear.jsonPath().getList("filmography.tconst"));
        assertEquals(List.of("writer", "director", "director"), byYear.jsonPath().getList("filmography.category"));
    }

    @Test
    void personErrors() {
        assertError(get("/people/nm0000000"), 404, "Person not found: nm0000000", "/api/v1/people/nm0000000");
        assertError(get("/people/nm12"), 400, "Invalid nconst: nm12", "/api/v1/people/nm12");
        assertError(get("/people/nm0634240", "sort", "votes"), 400,
                "Invalid sort. Expected one of: rating, year", "/api/v1/people/nm0634240");
    }
}
