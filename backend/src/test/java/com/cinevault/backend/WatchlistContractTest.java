package com.cinevault.backend;

import static io.restassured.RestAssured.given;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.restassured.http.ContentType;
import io.restassured.response.Response;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class WatchlistContractTest extends ContractTestBase {

    @Test
    void createUpdateAndDelete() {
        String userId = "user-" + UUID.randomUUID();
        Response created = given()
                .contentType(ContentType.JSON)
                .body(Map.of("tconst", "tt1375666", "status", "WANT_TO_WATCH"))
                .when()
                .post("/users/{userId}/watchlist", userId);
        created.then().statusCode(201);
        assertEquals(userId, created.jsonPath().getString("userId"));
        assertEquals("tt1375666", created.jsonPath().getString("tconst"));
        assertEquals("WANT_TO_WATCH", created.jsonPath().getString("status"));
        assertNull(created.jsonPath().get("userRating"));
        assertEquals("Inception", created.jsonPath().getString("primaryTitle"));
        assertEquals("movie", created.jsonPath().getString("titleType"));
        assertEquals(2010, created.jsonPath().getInt("startYear"));
        assertEquals(List.of("Action", "Adventure", "Sci-Fi"), created.jsonPath().getList("genres"));
        assertNear(8.8, created.jsonPath().getDouble("averageRating"));
        assertEquals(2589120, created.jsonPath().getInt("numVotes"));
        assertTrue(created.jsonPath().getString("addedAt").matches(
                "\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}\\.\\d{3}Z"));
        String addedAt = created.jsonPath().getString("addedAt");
        int id = created.jsonPath().getInt("id");

        Response again = given()
                .contentType(ContentType.JSON)
                .body(Map.of("tconst", "tt1375666", "status", "COMPLETED"))
                .when()
                .post("/users/{userId}/watchlist", userId);
        again.then().statusCode(201);
        assertEquals("COMPLETED", again.jsonPath().getString("status"));
        assertNull(again.jsonPath().get("userRating"));
        assertEquals(addedAt, again.jsonPath().getString("addedAt"));
        assertEquals(id, again.jsonPath().getInt("id"));

        Response listed = get("/users/" + userId + "/watchlist");
        listed.then().statusCode(200);
        assertEquals(1, listed.jsonPath().getList("$").size());
        assertEquals("COMPLETED", listed.jsonPath().getString("[0].status"));
        assertEquals(List.of(), get("/users/" + userId + "/watchlist", "status", "WANT_TO_WATCH").jsonPath().getList("$"));
        assertEquals(1, get("/users/" + userId + "/watchlist", "status", "COMPLETED").jsonPath().getList("$").size());

        Response rated = given()
                .contentType(ContentType.JSON)
                .body(Map.of("userRating", 9))
                .when()
                .patch("/users/{userId}/watchlist/{tconst}", userId, "tt1375666");
        rated.then().statusCode(200);
        assertEquals("COMPLETED", rated.jsonPath().getString("status"));
        assertEquals(9, rated.jsonPath().getInt("userRating"));
        assertEquals(addedAt, rated.jsonPath().getString("addedAt"));

        Response moved = given()
                .contentType(ContentType.JSON)
                .body(Map.of("status", "WATCHING"))
                .when()
                .patch("/users/{userId}/watchlist/{tconst}", userId, "tt1375666");
        assertEquals("WATCHING", moved.jsonPath().getString("status"));
        assertEquals(9, moved.jsonPath().getInt("userRating"));

        Response cleared = given()
                .contentType(ContentType.JSON)
                .body("{\"userRating\":null}")
                .when()
                .patch("/users/{userId}/watchlist/{tconst}", userId, "tt1375666");
        assertNull(cleared.jsonPath().get("userRating"));
        assertEquals("WATCHING", cleared.jsonPath().getString("status"));

        Response removed = given().when().delete("/users/{userId}/watchlist/{tconst}", userId, "tt1375666");
        removed.then().statusCode(204);
        assertEquals("", removed.getBody().asString());
        assertEquals(List.of(), get("/users/" + userId + "/watchlist").jsonPath().getList("$"));

        assertError(given().when().delete("/users/{userId}/watchlist/{tconst}", userId, "tt1375666"),
                404, "Watchlist entry not found: tt1375666", "/api/v1/users/" + userId + "/watchlist/tt1375666");
    }

    @Test
    void newestFirstAndUserIsolation() {
        String userId = "user-" + UUID.randomUUID();
        String other = "user-" + UUID.randomUUID();
        given().contentType(ContentType.JSON).body(Map.of("tconst", "tt1375666"))
                .when().post("/users/{userId}/watchlist", userId).then().statusCode(201);
        given().contentType(ContentType.JSON).body(Map.of("tconst", "tt0111161", "status", "WATCHING"))
                .when().post("/users/{userId}/watchlist", userId).then().statusCode(201);
        given().contentType(ContentType.JSON).body(Map.of("tconst", "tt0468569"))
                .when().post("/users/{userId}/watchlist", other).then().statusCode(201);

        Response mine = get("/users/" + userId + "/watchlist");
        assertEquals(List.of("tt0111161", "tt1375666"), mine.jsonPath().getList("tconst"));
        assertEquals("WANT_TO_WATCH", mine.jsonPath().getString("[1].status"));
        assertEquals(List.of("tt0468569"), get("/users/" + other + "/watchlist").jsonPath().getList("tconst"));
    }

    @Test
    void validation() {
        String userId = "user-" + UUID.randomUUID();
        assertError(given().contentType(ContentType.JSON).body(Map.of("tconst", "tt9999999"))
                        .when().post("/users/{userId}/watchlist", userId),
                404, "Title not found: tt9999999", "/api/v1/users/" + userId + "/watchlist");
        assertError(given().contentType(ContentType.JSON).body(Map.of("tconst", "tt12"))
                        .when().post("/users/{userId}/watchlist", userId),
                400, "Invalid tconst: tt12", "/api/v1/users/" + userId + "/watchlist");
        assertError(given().contentType(ContentType.JSON)
                        .body(Map.of("tconst", "tt1375666", "status", "want_to_watch"))
                        .when().post("/users/{userId}/watchlist", userId),
                400, "Invalid status. Expected one of: WANT_TO_WATCH, WATCHING, COMPLETED",
                "/api/v1/users/" + userId + "/watchlist");
        Response missingBody = given().contentType(ContentType.JSON).body("{}")
                .when().post("/users/{userId}/watchlist", userId);
        assertError(missingBody, 400, null, "/api/v1/users/" + userId + "/watchlist");
        assertTrue(missingBody.jsonPath().getString("message").contains("tconst"));

        assertError(get("/users/" + userId + "/watchlist", "status", "NOPE"),
                400, "Invalid status. Expected one of: WANT_TO_WATCH, WATCHING, COMPLETED",
                "/api/v1/users/" + userId + "/watchlist");

        assertError(given().contentType(ContentType.JSON).body(Map.of("userRating", 8))
                        .when().patch("/users/{userId}/watchlist/{tconst}", userId, "tt1375666"),
                404, "Watchlist entry not found: tt1375666", "/api/v1/users/" + userId + "/watchlist/tt1375666");

        given().contentType(ContentType.JSON).body(Map.of("tconst", "tt1375666", "status", "COMPLETED"))
                .when().post("/users/{userId}/watchlist", userId).then().statusCode(201);
        assertError(given().contentType(ContentType.JSON).body(Map.of("userRating", 11))
                        .when().patch("/users/{userId}/watchlist/{tconst}", userId, "tt1375666"),
                400, "userRating must be an integer between 1 and 10",
                "/api/v1/users/" + userId + "/watchlist/tt1375666");
        assertError(given().contentType(ContentType.JSON).body(Map.of("userRating", 0))
                        .when().patch("/users/{userId}/watchlist/{tconst}", userId, "tt1375666"),
                400, "userRating must be an integer between 1 and 10",
                "/api/v1/users/" + userId + "/watchlist/tt1375666");
        assertError(given().contentType(ContentType.JSON).body("{}")
                        .when().patch("/users/{userId}/watchlist/{tconst}", userId, "tt1375666"),
                400, "At least one of status or userRating is required",
                "/api/v1/users/" + userId + "/watchlist/tt1375666");
        Response current = get("/users/" + userId + "/watchlist");
        assertEquals("COMPLETED", current.jsonPath().getString("[0].status"));
        assertNull(current.jsonPath().get("[0].userRating"));

        String longId = "u".repeat(65);
        assertError(get("/users/" + longId + "/watchlist"), 400,
                "userId must be at most 64 characters", "/api/v1/users/" + longId + "/watchlist");
    }
}
