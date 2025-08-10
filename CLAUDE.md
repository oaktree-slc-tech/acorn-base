# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

Guru Framework - A production-tested Django base application providing REST-like API functionality without Django REST Framework. Used as a dependency for Guru Labs websites, featuring form-based validation and enhanced Django patterns.

## Architecture

### Core Components

The framework implements a specific MVC pattern:

**Models** (`models.py`):
- `GuruModel`: Base class with metadata access via `@classproperty` decorators
- `GuruTokenModel`: Uses token strings as primary keys instead of integers
- Fat models containing business logic, validation, and computed properties

**Views** (`views/base.py`):
- `GuruApiObjectManagementView`: Handles collections (`/objects/`) - GET list, POST create
- `GuruApiRestView`: Handles individual resources (`/objects/{id}/`) - GET, PUT, PATCH, DELETE
- Both classes require `model` and `modelform` attributes

**Forms** (`forms/base.py`):
- `GuruCoreForm`: Enhanced ModelForm with JSON support and nested validation
- All validation must go through forms, never direct model saves
- Forms handle both validation and persistence logic

### Request Processing Workflows

**Collection GET (GuruApiObjectManagementView)**:
1. `dispatch()` → `get()` 
2. `getQueryset()` → `getObjectManager()`
3. `getModelJsonData()` for serialization
4. `paginated_api_results()` with `request_pagination_components()`

**Collection POST (GuruApiObjectManagementView)**:
1. `dispatch()` → `post()`
2. `getRequestJsonData()` → `validateData()`
3. `getObject()` → `getObjectForm()` → `validate_form_data()`
4. `saveObjectData()` → response

**Resource Operations (GuruApiRestView)**:
- GET: `getObject(objectid)` → `getModelJsonData()`
- PUT/PATCH: `getObject()` → `validateData()` → `saveObjectData()`
- DELETE: `getObject()` → `delete()`

### Security Implementation

```python
from secure.helpers import api_request

# Pattern for securing endpoints
api_request(lambda user, request, vargs, vkwargs: user.is_authenticated)(ViewClass.as_view())
```

Supports Django sessions, API tokens, and HMAC-SHA1 signed requests.

## Commands

### Testing
```bash
# Run tests from tests.py
python -m pytest tests.py

# Run specific test class
python -m pytest tests.py::GuruLabsHelperTests

# With coverage
python -m pytest --cov=guru tests.py
```

### Development
```bash
# Install dependencies
pip install -r requirements.txt
pip install -r helpers/utils/requirements.txt

# Code style check (uses TABS)
python -m flake8 --extend-ignore=W191,E101,E117 .
```

## Implementation Pattern

Standard API endpoint implementation:

```python
from django.urls import re_path
import guru.forms as guru_forms
from guru.views import GuruApiObjectManagementView, GuruApiRestView
from secure.helpers import api_request

class ObjectForm(guru_forms.GuruCoreForm):
    class Meta:
        model = YourModel
        fields = '__all__'

class ObjectManagementView(GuruApiObjectManagementView):
    model = YourModel
    modelform = ObjectForm

class ObjectRestView(GuruApiRestView):
    model = YourModel
    modelform = ObjectForm

urlpatterns = [
    re_path(r'^objects/?$',
        api_request(lambda u, r, *a, **k: u.is_authenticated)(
            ObjectManagementView.as_view())),
    re_path(r'^objects/(?P<objectid>[a-zA-Z0-9]+)/?$',
        api_request(lambda u, r, *a, **k: u.is_authenticated)(
            ObjectRestView.as_view())),
]
```

## Key Methods to Override

- `getModelJsonData(instance, request)`: Customize JSON serialization
- `getQueryset(request)`: Apply filtering and permissions
- `saveObjectData(form, request)`: Custom save logic
- `getFormClass(request)`: Dynamic form selection
- `getObjectManager(request)`: Custom manager selection

## File Structure

- `views/base.py`: Core view classes (GuruApiObjectManagementView, GuruApiRestView)
- `forms/base.py`: GuruCoreForm and validation utilities
- `models.py`: GuruModel, GuruTokenModel base classes
- `helpers/__init__.py`: Utility functions (create_token, parse_request, GuruLabsJsonEncoder)
- `apisettings.py`: Configuration constants
- `test.py`: GuruBaseTestCase, mute_signals utility
- `filter/unified_search.py`: Unified search implementation

## Coding Standards

- **Indentation**: TABS only
- **Class names**: CamelCase
- **Method names**: lowercase
- **Constants**: ALL_CAPS in apisettings.py
- **Inner scope variables**: underscore prefix

## Testing Utilities

- `GuruBaseTestCase`: Enhanced TestCase with request factory helpers
- `mute_signals`: Context manager to disable Django signals
- `AttachRequestFactoryHeadersMixin`: Add headers to test requests

## Dependencies

Requires the Secure application for API authentication (included as submodule in Guru Labs projects).

## Extracted Patterns

The `extracted_patterns/` directory contains reusable patterns for new Django projects as an alternative to Django REST Framework.