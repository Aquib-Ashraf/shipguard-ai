import pytest

from app.services.targets.network_budget import (
    ExternalNetworkBudget,
    NetworkBudgetExceeded,
    MAX_EXTERNAL_REQUESTS,
    MAX_EXTERNAL_BYTES,
    MAX_CONCURRENT_FETCHES,
)


def test_request_limit():
    budget = ExternalNetworkBudget()

    for _ in range(MAX_EXTERNAL_REQUESTS):
        budget.acquire()
        budget.release()

    with pytest.raises(NetworkBudgetExceeded):
        budget.acquire()


def test_aggregate_byte_limit():
    budget = ExternalNetworkBudget()

    budget.consume(MAX_EXTERNAL_BYTES // 2)
    budget.consume(MAX_EXTERNAL_BYTES // 2)

    with pytest.raises(NetworkBudgetExceeded):
        budget.consume(1)


def test_concurrency_limit():
    budget = ExternalNetworkBudget()

    for _ in range(MAX_CONCURRENT_FETCHES):
        budget.acquire()

    with pytest.raises(NetworkBudgetExceeded):
        budget.acquire()

    budget.release()
    budget.acquire()

    assert budget.active == MAX_CONCURRENT_FETCHES


def test_contexts_have_independent_budgets():
    first = ExternalNetworkBudget()
    second = ExternalNetworkBudget()

    first.acquire()
    first.consume(1024)

    assert second.requests == 0
    assert second.bytes_received == 0
    assert second.active == 0


def test_exhausted_budget_rejects_new_requests():
    budget = ExternalNetworkBudget()
    budget.consume(MAX_EXTERNAL_BYTES)

    with pytest.raises(NetworkBudgetExceeded):
        budget.acquire()
