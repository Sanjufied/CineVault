package com.cinevault.backend;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.restassured.response.Response;
import java.util.List;
import org.junit.jupiter.api.Test;

class TitleSearchContractTest extends ContractTestBase {

    @Test
    void defaultsExcludeAdultTitles() {
        Response response = get("/titles/search");
        response.then().statusCode(200);
        assertEquals(0, response.jsonPath().getInt("number"));
        assertEquals(20, response.jsonPath().getInt("size"));
        assertEquals(14, response.jsonPath().getInt("totalElements"));
        assertEquals(1, response.jsonPath().getInt("totalPages"));
        List<String> ids = response.jsonPath().getList("content.tconst");
        assertEquals(14, ids.size());
        assertTrue(!ids.contains("tt0000003"));
        assertEquals("tt0000002", ids.get(0));
        assertEquals("tvSeries", response.jsonPath().getString("content.find { it.tconst == 'tt0903747' }.titleType"));
        assertEquals("Drama", response.jsonPath().getString("content.find { it.tconst == 'tt0111161' }.genres[0]"));
        assertNear(9.3, response.jsonPath().getDouble("content.find { it.tconst == 'tt0111161' }.averageRating"));
        assertEquals(2821398, response.jsonPath().getInt("content.find { it.tconst == 'tt0111161' }.numVotes"));
    }

    @Test
    void blankQueryIsIgnored() {
        Response response = get("/titles/search", "q", "   ");
        response.then().statusCode(200);
        assertEquals(14, response.jsonPath().getInt("totalElements"));
    }

    @Test
    void relevanceOrdersExactTitleBeforePrefix() {
        Response response = get("/titles/search", "q", "Inception");
        response.then().statusCode(200);
        assertEquals(List.of("tt1375666", "tt0000007"), response.jsonPath().getList("content.tconst"));
        assertEquals(List.of("Action", "Adventure", "Sci-Fi"), response.jsonPath().getList("content[0].genres"));
        assertNear(8.8, response.jsonPath().getDouble("content[0].averageRating"));
    }

    @Test
    void containsMatchIsCaseInsensitive() {
        Response response = get("/titles/search", "q", "dark knight");
        assertEquals(List.of("tt0468569"), response.jsonPath().getList("content.tconst"));
    }

    @Test
    void likeWildcardsAreEscaped() {
        assertEquals(0, get("/titles/search", "q", "%").jsonPath().getInt("totalElements"));
        assertEquals(0, get("/titles/search", "q", "_").jsonPath().getInt("totalElements"));
    }

    @Test
    void filtersCombine() {
        Response response = get("/titles/search",
                "type", "movie",
                "genre", "Sci-Fi",
                "minRating", 8.5,
                "yearFrom", 2010,
                "yearTo", 2014);
        response.then().statusCode(200);
        assertEquals(List.of("tt1375666", "tt0816692"), response.jsonPath().getList("content.tconst"));
        assertEquals(2, response.jsonPath().getInt("totalElements"));
    }

    @Test
    void genreFilterIsCaseInsensitive() {
        List<String> upper = get("/titles/search", "genre", "Sci-Fi").jsonPath().getList("content.tconst");
        List<String> lower = get("/titles/search", "genre", "sci-fi").jsonPath().getList("content.tconst");
        assertEquals(upper, lower);
    }

    @Test
    void typeFilters() {
        assertEquals(8, get("/titles/search", "type", "movie").jsonPath().getInt("totalElements"));
        assertEquals(List.of("tt0000001"), get("/titles/search", "type", "short").jsonPath().getList("content.tconst"));
        assertEquals(List.of("tt0903747"), get("/titles/search", "type", "tvSeries").jsonPath().getList("content.tconst"));
        Response mini = get("/titles/search", "type", "tvMiniSeries");
        assertEquals(List.of("tt0185906"), mini.jsonPath().getList("content.tconst"));
        assertEquals("tvMiniSeries", mini.jsonPath().getString("content[0].titleType"));
    }

    @Test
    void minRatingIncludesLowVoteTitles() {
        assertEquals(List.of("tt0000002", "tt0111161", "tt0468569"),
                get("/titles/search", "type", "movie", "minRating", 9).jsonPath().getList("content.tconst"));
    }

    @Test
    void yearWindow() {
        assertEquals(List.of("tt1375666", "tt0000007", "tt0000005"),
                get("/titles/search", "type", "movie", "yearFrom", 2010, "yearTo", 2012).jsonPath().getList("content.tconst"));
    }

    @Test
    void pagination() {
        Response first = get("/titles/search", "type", "movie", "page", 0, "size", 2);
        assertEquals(8, first.jsonPath().getInt("totalElements"));
        assertEquals(4, first.jsonPath().getInt("totalPages"));
        assertEquals(0, first.jsonPath().getInt("number"));
        assertEquals(2, first.jsonPath().getInt("size"));
        assertEquals(List.of("tt0000002", "tt0111161"), first.jsonPath().getList("content.tconst"));

        Response last = get("/titles/search", "type", "movie", "page", 3, "size", 2);
        assertEquals(List.of("tt0000005", "tt0000004"), last.jsonPath().getList("content.tconst"));
        assertNull(last.jsonPath().get("content[1].averageRating"));
        assertNull(last.jsonPath().get("content[1].numVotes"));

        Response beyond = get("/titles/search", "type", "movie", "page", 4, "size", 2);
        beyond.then().statusCode(200);
        assertEquals(List.of(), beyond.jsonPath().getList("content"));
        assertEquals(8, beyond.jsonPath().getInt("totalElements"));
        assertEquals(4, beyond.jsonPath().getInt("number"));
    }

    @Test
    void rejectsBadParameters() {
        assertError(get("/titles/search", "size", 51), 400, "size must be between 1 and 50", "/api/v1/titles/search");
        assertError(get("/titles/search", "size", 0), 400, "size must be between 1 and 50", "/api/v1/titles/search");
        assertError(get("/titles/search", "page", -1), 400, "page must be >= 0", "/api/v1/titles/search");
        assertError(get("/titles/search", "type", "Movie"), 400,
                "Invalid type. Expected one of: movie, short, tvSeries, tvMiniSeries", "/api/v1/titles/search");
        assertError(get("/titles/search", "genre", "Nope"), 400, "Unknown genre: Nope", "/api/v1/titles/search");
        assertError(get("/titles/search", "minRating", -0.1), 400, "minRating must be between 0 and 10", "/api/v1/titles/search");
        assertError(get("/titles/search", "minRating", 10.1), 400, "minRating must be between 0 and 10", "/api/v1/titles/search");
        assertError(get("/titles/search", "minRating", "NaN"), 400, "minRating must be between 0 and 10", "/api/v1/titles/search");
        assertError(get("/titles/search", "yearFrom", 2020, "yearTo", 2010), 400,
                "yearFrom must be less than or equal to yearTo", "/api/v1/titles/search");
    }

    @Test
    void rejectsNonNumericPage() {
        Response response = get("/titles/search", "page", "nope");
        assertError(response, 400, null, "/api/v1/titles/search");
        assertTrue(response.jsonPath().getString("message").contains("page"));
    }
}
