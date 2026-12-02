def test_registration_login_and_protected_me(client):
    response = client.post("/api/v1/auth/register", json={"name": "A User", "email": "a@example.com", "password": "long-enough-password"})
    assert response.status_code == 201
    assert "password_hash" not in response.json()
    assert client.post("/api/v1/auth/register", json={"name": "A", "email": "a@example.com", "password": "long-enough-password"}).status_code == 409
    token = client.post("/api/v1/auth/login", data={"username": "a@example.com", "password": "long-enough-password"}).json()["access_token"]
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.post("/api/v1/auth/login", data={"username": "a@example.com", "password": "bad-password"}).status_code == 401


def test_category_transaction_budget_and_analytics(authenticated):
    category = authenticated.post("/api/v1/categories", json={"name": "Food"})
    assert category.status_code == 201
    category_id = category.json()["id"]
    transaction = authenticated.post("/api/v1/transactions", json={"category_id": category_id, "amount": "35.50", "transaction_type": "expense", "description": "Lunch", "transaction_date": "2025-02-10"})
    assert transaction.status_code == 201
    assert authenticated.get("/api/v1/transactions?limit=1").json()[0]["description"] == "Lunch"
    assert authenticated.get("/api/v1/analytics/summary?start_date=2025-01-01&end_date=2025-12-31").json()["total_expenses"] == 35.5
    assert authenticated.get("/api/v1/analytics/category-breakdown").json()[0]["category_name"] == "Food"
    budget = authenticated.post("/api/v1/budgets", json={"category_id": category_id, "amount": "30.00", "month": 2, "year": 2025})
    assert budget.status_code == 201
    assert authenticated.post("/api/v1/budgets", json={"category_id": category_id, "amount": "30.00", "month": 2, "year": 2025}).status_code == 409
    status = authenticated.get("/api/v1/analytics/budget-status").json()[0]
    assert status["exceeded"] is True
    transaction_id = transaction.json()["id"]
    assert authenticated.put(f"/api/v1/transactions/{transaction_id}", json={"category_id": category_id, "amount": "40.00", "transaction_type": "expense", "transaction_date": "2025-02-11"}).status_code == 200
    assert authenticated.delete(f"/api/v1/transactions/{transaction_id}").status_code == 204


def test_user_cannot_access_another_users_resource(client):
    client.post("/api/v1/auth/register", json={"name": "One", "email": "one@example.com", "password": "long-enough-password"})
    token1 = client.post("/api/v1/auth/login", data={"username": "one@example.com", "password": "long-enough-password"}).json()["access_token"]
    cat = client.post("/api/v1/categories", headers={"Authorization": f"Bearer {token1}"}, json={"name": "Private"}).json()
    client.post("/api/v1/auth/register", json={"name": "Two", "email": "two@example.com", "password": "long-enough-password"})
    token2 = client.post("/api/v1/auth/login", data={"username": "two@example.com", "password": "long-enough-password"}).json()["access_token"]
    denied = client.post("/api/v1/transactions", headers={"Authorization": f"Bearer {token2}"}, json={"category_id": cat["id"], "amount": "1", "transaction_type": "expense", "transaction_date": "2025-01-01"})
    assert denied.status_code == 404

