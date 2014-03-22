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

def error_report(err, err_traceback=None, include_message=False):
	''' Create an error report from an OperationError object and traceback string
		
		@input err (OperationError instance) : operation error instance which should
			be used to create the error report
		@input err_traceback (string) : A string containing a traceback that should 
			be added to the error report
		@input include_message (default=False) : Add the error message to the report
			in addition to the error user message, details, and traceback

		@returns : String which contains any user messages, details, traeback, and 
			(optionally) the error message
	'''
	edetails = (err.user_message, err.details, err_traceback)
	if include_message: details_list = (err.message, ) + detail_list
	return '\n'.join([unicode(s) for s in edetails if s is not None])

def operation_error(err, response, err_traceback=None):
    ''' Return JSON encoded error message to user
    '''
    # Log error and user message
    logger.error(error_report(err, err_traceback, include_message=True))
    # Send API fail code to client
    response[guru.apisettings.API_STATUS] = guru.apisettings.API_FAIL
    # Append error details
    if err.error_code: response[settings.API_ERROR] = err.error_code
    if err.user_message: response[settings.API_MESSAGE] = err.user_message
    # Return a specific status code to user
    if err.http_code:
        return HttpResponse(content=json.dumps(response), status=err.http_code)
    # Generic bad request response code
    return HttpResponseBadRequest(json.dumps(response))