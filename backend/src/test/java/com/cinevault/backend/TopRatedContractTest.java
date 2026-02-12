package com.cinevault.backend;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.restassured.response.Response;
import java.util.List;
import org.junit.jupiter.api.Test;

class TopRatedContractTest extends ContractTestBase {

    @Test
    void defaultsToMoviesAboveTheVoteFloor() {
        Response response = get("/titles/top-rated");
        response.then().statusCode(200);
        assertEquals(List.of(1, 2, 3, 4), response.jsonPath().getList("rank"));
        assertEquals(List.of("tt0111161", "tt0468569", "tt1375666", "tt0816692"), response.jsonPath().getList("tconst"));
        assertEquals("The Shawshank Redemption", response.jsonPath().getString("[0].primaryTitle"));
        assertEquals("movie", response.jsonPath().getString("[0].titleType"));
        assertNear(9.3, response.jsonPath().getDouble("[0].averageRating"));
        assertEquals(2821398, response.jsonPath().getInt("[0].numVotes"));
        List<String> ids = response.jsonPath().getList("tconst");
        assertTrue(!ids.contains("tt0000002"));
        assertTrue(!ids.contains("tt0000003"));
    }

    @Test
    void seriesAndGenre() {
        Response series = get("/titles/top-rated", "type", "tvSeries");
        assertEquals(List.of("tt0903747"), series.jsonPath().getList("tconst"));
        assertEquals(1, series.jsonPath().getInt("[0].rank"));
        assertEquals(List.of("Crime", "Drama", "Thriller"), series.jsonPath().getList("[0].genres"));

        Response drama = get("/titles/top-rated", "genre", "Drama");
        assertEquals(List.of("tt0111161", "tt0468569", "tt0816692"), drama.jsonPath().getList("tconst"));
    }

    @Test
    void zeroVoteFloorStillHidesAdultTitles() {
        Response response = get("/titles/top-rated", "minVotes", 0);
        assertEquals("tt0000002", response.jsonPath().getString("[0].tconst"));
        assertNear(9.9, response.jsonPath().getDouble("[0].averageRating"));
        assertTrue(!response.jsonPath().getList("tconst").contains("tt0000003"));
    }

    @Test
    void unknownButValidGenreIsEmpty() {
        Response response = get("/titles/top-rated", "genre", "Western");
        response.then().statusCode(200);
        assertEquals(List.of(), response.jsonPath().getList("$"));
    }

    @Test
    void rejectsBadParameters() {
        assertError(get("/titles/top-rated", "type", "short"), 400,
                "Invalid type. Expected one of: movie, tvSeries", "/api/v1/titles/top-rated");
        assertError(get("/titles/top-rated", "minVotes", -1), 400, "minVotes must be >= 0", "/api/v1/titles/top-rated");
        assertError(get("/titles/top-rated", "genre", "Nope"), 400, "Unknown genre: Nope", "/api/v1/titles/top-rated");
    }
}
