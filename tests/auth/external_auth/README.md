# External Authentication Tests

This directory contains all tests for external authentication (Okta, Azure AD, Google, etc.)

## Test Files

- `test_external_auth.py` - Basic external auth tests
- `test_external_auth_complete.py` - Comprehensive external auth test suite
- `verify_external_auth.py` - External auth verification script
- `EXTERNAL_AUTH_TESTING_GUIDE.md` - Complete testing guide

## Running Tests

```bash
# Run all external auth tests
pytest tests/auth/external_auth/ -v

# Run specific test file
pytest tests/auth/external_auth/test_external_auth.py -v

# Run with coverage
pytest tests/auth/external_auth/ --cov=api.features.auth --cov-report=html
```

