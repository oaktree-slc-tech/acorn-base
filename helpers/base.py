import logging

from django.conf import settings

from ..errors import OperationError, AuthError, ConfigurationError, \
	ConnectionError, ParseError, operation_error
from .. import apisettings as gapicodes
from .. import auth as guru_auth

from .utils.object import gextend, assignproperty, assignkey, each, pick, omit

logger = logging.getLogger(__name__)


def gsetting(name, default=None): return getattr(settings, name, default)
