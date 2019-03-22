import logging

from django.conf import settings

from .. import apisettings as gapicodes
from .. import auth as guru_auth
from ..errors import OperationError, AuthError, ConfigurationError, \
	ConnectionError, ParseError, operation_error
from ..signals.signals import pre_command, post_command

from .utils.object import gextend, assignproperty, assignkey, each, pick, omit

logger = logging.getLogger(__name__)


def gsetting(name, default=None): return getattr(settings, name, default)


def signalcommand(func):
	'''	Decorator which allows for a management command to send out a pre signal
		prior to beginning the command operation and a post signal upon a completion.
		Uses `guru.signals.pre_command` and `guru.signals.post_command`.
	'''
	def inner(self, *args, **kwargs):
		pre_command.send(type(self), args=args, kwargs=kwargs)
		ret = func(self, *args, **kwargs)
		post_command.send(type(self), args=args, kwargs=kwargs, outcome=ret)
		return ret

	return inner
	