SPEC = {
    "openapi": "3.0.3",
    "info": {
        "title": "Motion Fighter API",
        "version": "1.0.0",
        "description": "Version 1 of the Motion Fighter API. Authenticated calls use an HttpOnly JWT cookie named access_token.",
    },
    "servers": [
        {"url": "https://rajansidhu-comp4537.duckdns.org/motionfighter"},
        {"url": "http://localhost:5001"},
    ],
    "paths": {
        "/api/v1/auth/register": {
            "post": {
                "summary": "Register a user",
                "requestBody": {"required": True, "content": {"application/json": {"example": {"email": "new@student.com", "password": "secret"}}}},
                "responses": {"201": {"description": "Account created"}, "409": {"description": "Email already used"}},
            }
        },
        "/api/v1/auth/login": {
            "post": {
                "summary": "Log in",
                "requestBody": {"required": True, "content": {"application/json": {"example": {"email": "john@john.com", "password": "123"}}}},
                "responses": {"200": {"description": "Cookie set"}, "401": {"description": "Invalid credentials"}},
            }
        },
        "/api/v1/auth/logout": {
            "post": {"summary": "Log out", "responses": {"200": {"description": "Cookie cleared"}}}
        },
        "/api/v1/auth/me": {
            "get": {"summary": "Read the signed-in profile and free-call count", "security": [{"cookie": []}], "responses": {"200": {"description": "Profile"}, "401": {"description": "Not signed in"}}}
        },
        "/api/v1/users/me": {
            "get": {"summary": "Same profile as /auth/me. Not counted against the free allowance.", "security": [{"cookie": []}], "responses": {"200": {"description": "Profile"}, "401": {"description": "Not signed in"}}}
        },
        "/api/v1/plans": {
            "get": {"summary": "List saved plans", "security": [{"cookie": []}], "responses": {"200": {"description": "Plans"}}},
            "post": {
                "summary": "Create a plan with VideoPrism",
                "security": [{"cookie": []}],
                "requestBody": {"required": True, "content": {"application/json": {"example": {"prompt": "wave hello"}}}},
                "responses": {"201": {"description": "Plan created"}, "400": {"description": "Missing prompt"}},
            },
        },
        "/api/v1/plans/{id}": {
            "get": {"summary": "Read one plan", "security": [{"cookie": []}], "responses": {"200": {"description": "Plan"}, "404": {"description": "Not found"}}},
            "patch": {
                "summary": "Update a plan note",
                "security": [{"cookie": []}],
                "requestBody": {"required": True, "content": {"application/json": {"example": {"note": "practice wave"}}}},
                "responses": {"200": {"description": "Updated"}, "400": {"description": "Bad note"}, "404": {"description": "Not found"}},
            },
            "delete": {"summary": "Delete a plan", "security": [{"cookie": []}], "responses": {"200": {"description": "Deleted"}, "404": {"description": "Not found"}}},
        },
        "/api/v1/games/join": {"post": {"summary": "Join or create a match", "security": [{"cookie": []}], "responses": {"200": {"description": "Joined"}, "201": {"description": "Waiting"}}}},
        "/api/v1/games/current": {"get": {"summary": "Read the current match. Not counted against the free allowance.", "security": [{"cookie": []}], "responses": {"200": {"description": "Match"}}}},
        "/api/v1/games/{id}/throw": {
            "post": {
                "summary": "Send a webcam clip. VideoPrism chooses rock, paper, or scissors.",
                "security": [{"cookie": []}],
                "requestBody": {"required": True, "content": {"application/json": {"example": {"frames": ["data:image/jpeg;base64,..."]}}}},
                "responses": {"200": {"description": "Throw recorded"}},
            }
        },
        "/api/v1/admin/users": {"get": {"summary": "User consumption. Administrator only.", "security": [{"cookie": []}], "responses": {"200": {"description": "Users"}, "403": {"description": "Not an administrator"}}}},
        "/api/v1/admin/stats": {"get": {"summary": "Endpoint statistics. Administrator only.", "security": [{"cookie": []}], "responses": {"200": {"description": "Stats"}, "403": {"description": "Not an administrator"}}}},
    },
}
