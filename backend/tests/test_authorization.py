from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from apps.dependencies.authorization import require_permission, user_permissions
from apps.dependencies.auth import get_current_platform_super_admin

def make_user(role_name: str):
    return SimpleNamespace(role=SimpleNamespace(role_name=role_name))


@pytest.mark.parametrize(
    ("role_name", "permission", "allowed"),
    [
        ("Admin", "operations:write", True),
        ("Operations Director", "operations:write", True),
        ("CEO", "operations:read", True),
        ("CEO", "operations:write", False),
        ("Customer Success Manager", "customers:write", True),
        ("Customer Success Manager", "operations:write", False),
        ("Support Agent", "operations:read", True),
        ("Support Agent", "customers:write", False),
        ("Unknown Role", "operations:read", False),
    ],
)
def test_role_permission_policy(role_name, permission, allowed):
    dependency = require_permission(permission)

    if allowed:
        assert dependency(current_user=make_user(role_name)).role.role_name == role_name
    else:
        with pytest.raises(HTTPException) as error:
            dependency(current_user=make_user(role_name))

        assert error.value.status_code == 403


def test_admin_receives_customer_write_permission():
    assert "customers:write" in user_permissions(make_user("Admin"))


def test_platform_access_allows_only_scoped_super_admin():
    super_admin = SimpleNamespace(
        company_id=None,
        role=SimpleNamespace(role_name="Super Admin"),
        _dispatchiq_token_scope="platform",
    )

    result = get_current_platform_super_admin(super_admin)

    assert result is super_admin


def test_company_admin_cannot_access_platform_endpoints():
    company_admin = SimpleNamespace(
        company_id=1,
        role=SimpleNamespace(role_name="Admin"),
        _dispatchiq_token_scope="company",
    )

    with pytest.raises(HTTPException) as error:
        get_current_platform_super_admin(company_admin)

    assert error.value.status_code == 403
