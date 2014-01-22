#! RLabs Errors and Warnings
import json, traceback
from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest

import guru.apisettings

# Error Classes

class OperationError(Exception):
	def __init__(self, message, error_code=None, user_message=None, http_code=None):
		Exception.__init__(self, message)
		self.error_code = error_code
		self.user_message = user_message
		self.http_code = http_code


class AuthError(OperationError):
	def __init__(self, message, error_code=None, user_message=None):
		OperationError.__init__(self, message, error_code, user_message)


class ConfigurationError(OperationError):
	def __init__(self, message, error_code=None, user_message=None):
		OperationError.__init__(self, message, error_code, user_message)


class ConnectionError(OperationError):
	def __init__(self, message, error_code=None, user_message=None):
		OperationError.__init__(self, message, error_code, user_message)


class ParseError(OperationError):
	def __init__(self, message, error_code=None, user_message=None):
		OperationError.__init__(self, message, error_code, user_message)


# Helper Methods
def operation_error(err, response):
    '''Return JSON encoded error message to user'''

    print traceback.print_exc()
    response[guru.apisettings.API_STATUS] = guru.apisettings.API_FAIL
    if err.error_code: response[settings.API_ERROR] = err.error_code
    if err.user_message: response[settings.API_MESSAGE] = err.user_message
    if err.http_code:
        return HttpResponse(content=json.dumps(response), status=err.http_code)
    return HttpResponseBadRequest(json.dumps(response))