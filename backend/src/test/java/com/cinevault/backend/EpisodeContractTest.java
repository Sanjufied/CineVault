package com.cinevault.backend;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.restassured.response.Response;
import java.util.List;
import org.junit.jupiter.api.Test;

class EpisodeContractTest extends ContractTestBase {

    @Test
    void seasonEpisodesAreOrdered() {
        Response response = get("/titles/tt0903747/seasons/1");
        response.then().statusCode(200);
        assertEquals(List.of("tt0959621", "tt1054724"), response.jsonPath().getList("tconst"));
        assertEquals(1, response.jsonPath().getInt("[0].seasonNumber"));
        assertEquals(1, response.jsonPath().getInt("[0].episodeNumber"));
        assertEquals("Pilot", response.jsonPath().getString("[0].primaryTitle"));
        assertEquals(2008, response.jsonPath().getInt("[0].startYear"));
        assertEquals(58, response.jsonPath().getInt("[0].runtimeMinutes"));
        assertNear(9.1, response.jsonPath().getDouble("[0].averageRating"));
        assertEquals("Cat's in the Bag...", response.jsonPath().getString("[1].primaryTitle"));
        assertEquals(2, response.jsonPath().getInt("[1].episodeNumber"));
    }

    @Test
    void otherSeasonAndEmptySeason() {
        assertEquals(List.of("tt0000010"), get("/titles/tt0903747/seasons/2").jsonPath().getList("tconst"));
        Response empty = get("/titles/tt0903747/seasons/3");
        empty.then().statusCode(200);
        assertEquals(List.of(), empty.jsonPath().getList("$"));
        Response movie = get("/titles/tt0111161/seasons/1");
        movie.then().statusCode(200);
        assertEquals(List.of(), movie.jsonPath().getList("$"));
    }

    @Test
    void seasonErrors() {
        assertError(get("/titles/tt9999999/seasons/1"), 404, "Title not found: tt9999999", "/api/v1/titles/tt9999999/seasons/1");
        assertError(get("/titles/tt0903747/seasons/0"), 400, "seasonNumber must be >= 1", "/api/v1/titles/tt0903747/seasons/0");
        assertError(get("/titles/tt0903747/seasons/abc"), 400, null, "/api/v1/titles/tt0903747/seasons/abc");
    }
}
