#! RLabs Errors and Warnings
import json, traceback, logging
from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest

import guru.apisettings

logger = logging.getLogger(__name__)

# Error Classes

class OperationError(Exception):
	def __init__(self, message, error_code=None, user_message=None, 
			http_code=None, details=None):
		Exception.__init__(self, message)
		self.error_code = error_code
		self.user_message = user_message
		self.http_code = http_code
		self.details=details


class AuthError(OperationError):
	def __init__(self, message, error_code=None, user_message=None, details=None, **kwargs):
		OperationError.__init__(self, message, error_code, user_message, **kwargs)


class ConfigurationError(OperationError):
	def __init__(self, message, error_code=None, user_message=None, details=None, **kwargs):
		OperationError.__init__(self, message, error_code, user_message, **kwargs)


class ConnectionError(OperationError):
	def __init__(self, message, error_code=None, user_message=None, **kwargs):
		OperationError.__init__(self, message, error_code, user_message, **kwargs)


class ParseError(OperationError):
	def __init__(self, message, error_code=None, user_message=None, **kwargs):
		OperationError.__init__(self, message, error_code, user_message, **kwargs)


# Helper Methods
def operation_error(err, response, logmodel=None):
    '''Return JSON encoded error message to user'''

    print traceback.print_exc()
    response[guru.apisettings.API_STATUS] = guru.apisettings.API_FAIL
    if err.error_code: response[settings.API_ERROR] = err.error_code
    if err.user_message: response[settings.API_MESSAGE] = err.user_message
    if err.http_code:
        return HttpResponse(content=json.dumps(response), status=err.http_code)
    if logmodel: logmodel.error(err.message, details=err.details)
    return HttpResponseBadRequest(json.dumps(response))