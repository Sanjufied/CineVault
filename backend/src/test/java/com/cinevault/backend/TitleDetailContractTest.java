package com.cinevault.backend;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.restassured.response.Response;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class TitleDetailContractTest extends ContractTestBase {

    @Test
    void movieDetail() {
        Response response = get("/titles/tt1375666");
        response.then().statusCode(200);
        assertEquals("tt1375666", response.jsonPath().getString("tconst"));
        assertEquals("Inception", response.jsonPath().getString("primaryTitle"));
        assertEquals("Inception", response.jsonPath().getString("originalTitle"));
        assertEquals("movie", response.jsonPath().getString("titleType"));
        assertEquals(2010, response.jsonPath().getInt("startYear"));
        assertNull(response.jsonPath().get("endYear"));
        assertEquals(148, response.jsonPath().getInt("runtimeMinutes"));
        assertEquals(List.of("Action", "Adventure", "Sci-Fi"), response.jsonPath().getList("genres"));
        assertFalse(response.jsonPath().getBoolean("isAdult"));
        assertNear(8.8, response.jsonPath().getDouble("rating.averageRating"));
        assertEquals(2589120, response.jsonPath().getInt("rating.numVotes"));
        assertEquals(List.of(1, 3, 4), response.jsonPath().getList("credits.ordering"));
        Map<String, Object> lead = response.jsonPath().getMap("credits[0]");
        assertEquals("nm0000138", lead.get("nconst"));
        assertEquals("Leonardo DiCaprio", lead.get("primaryName"));
        assertEquals("actor", lead.get("category"));
        assertEquals(List.of("Cobb"), lead.get("characters"));
        assertEquals("director", response.jsonPath().getString("credits[2].category"));
        assertEquals(List.of(), response.jsonPath().getList("credits[2].characters"));
        assertEquals("Christopher Nolan", response.jsonPath().getString("credits[2].primaryName"));
    }

    @Test
    void parsesCharacterApostrophe() {
        Response response = get("/titles/tt0111161");
        String character = response.jsonPath().getString("credits.find { it.nconst == 'nm0000151' }.characters[0]");
        assertEquals("Ellis Boyd 'Red' Redding", character);
    }

    @Test
    void seriesEndYearAndEpisodeType() {
        Response series = get("/titles/tt0903747");
        assertEquals("tvSeries", series.jsonPath().getString("titleType"));
        assertEquals(2013, series.jsonPath().getInt("endYear"));
        assertEquals("tvEpisode", get("/titles/tt0959621").jsonPath().getString("titleType"));
        assertEquals("tvMiniSeries", get("/titles/tt0185906").jsonPath().getString("titleType"));
    }

    @Test
    void unratedAndAdultTitles() {
        Response unrated = get("/titles/tt0000004");
        unrated.then().statusCode(200);
        assertNull(unrated.jsonPath().get("rating"));
        assertEquals(List.of(), unrated.jsonPath().getList("credits"));
        Response adult = get("/titles/tt0000003");
        adult.then().statusCode(200);
        assertTrue(adult.jsonPath().getBoolean("isAdult"));
    }

    @Test
    void creditsAreCappedAtFifteen() {
        Response response = get("/titles/tt0000005");
        List<Integer> ordering = response.jsonPath().getList("credits.ordering");
        assertEquals(15, ordering.size());
        assertEquals(1, ordering.get(0));
        assertEquals(15, ordering.get(14));
        assertEquals("Cast Member 01", response.jsonPath().getString("credits[0].primaryName"));
        assertEquals(List.of("Role 01"), response.jsonPath().getList("credits[0].characters"));
        assertTrue(!ordering.contains(16));
    }

    @Test
    void missingAndInvalidIds() {
        assertError(get("/titles/tt9999999"), 404, "Title not found: tt9999999", "/api/v1/titles/tt9999999");
        assertError(get("/titles/tt12"), 400, "Invalid tconst: tt12", "/api/v1/titles/tt12");
    }
}
