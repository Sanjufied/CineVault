package com.cinevault.backend;

import static io.restassured.RestAssured.given;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.restassured.RestAssured;
import io.restassured.response.Response;
import org.junit.jupiter.api.BeforeEach;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

/**
 * Black-box contract shared with backend-fastapi/tests.
 * The same sample catalog is loaded from db/init.sql.
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@Testcontainers
public abstract class ContractTestBase {

    @Container
    static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer("postgres:16-alpine")
            .withInitScript("db/init.sql");

    @DynamicPropertySource
    static void datasource(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("spring.jpa.hibernate.ddl-auto", () -> "none");
        registry.add("spring.jpa.open-in-view", () -> "false");
    }

    @LocalServerPort
    int port;

    @BeforeEach
    void setUpRestAssured() {
        RestAssured.port = port;
        RestAssured.basePath = "/api/v1";
        RestAssured.enableLoggingOfRequestAndResponseIfValidationFails();
    }

    protected static void assertNear(double expected, double actual) {
        assertEquals(expected, actual, 0.001);
    }

    protected static void assertError(Response response, int status, String message, String path) {
        response.then().statusCode(status);
        assertEquals(status, response.jsonPath().getInt("status"));
        assertEquals(phrase(status), response.jsonPath().getString("error"));
        assertTrue(response.jsonPath().getString("timestamp").matches(
                "\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}\\.\\d{3}Z"));
        assertTrue(response.jsonPath().getString("message") != null && !response.jsonPath().getString("message").isBlank());
        if (message != null) {
            assertEquals(message, response.jsonPath().getString("message"));
        }
        if (path != null) {
            assertEquals(path, response.jsonPath().getString("path"));
        }
    }

    protected static Response get(String path, Object... params) {
        return given().queryParams(params.length == 0 ? java.util.Map.of() : query(params)).when().get(path);
    }

    private static java.util.Map<String, Object> query(Object... params) {
        java.util.Map<String, Object> values = new java.util.LinkedHashMap<>();
        for (int i = 0; i < params.length; i += 2) {
            values.put(String.valueOf(params[i]), params[i + 1]);
        }
        return values;
    }

    private static String phrase(int status) {
        return switch (status) {
            case 400 -> "Bad Request";
            case 404 -> "Not Found";
            case 500 -> "Internal Server Error";
            default -> throw new IllegalArgumentException("unexpected status " + status);
        };
    }
}
