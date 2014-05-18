#! RLabs Errors and Warnings
import json, traceback, logging
from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest

import guru.apisettings

logger = logging.getLogger(__name__)

# Error Classes

class OperationError(Exception):
	'''	Guru error used to provide data about operation and application errors

		@input message: Message describing the error
		@input error_code (default=None): Error code describing the type of error
		@input user_message (default=None): User facing message describing the error
		@input http_code (default=None): Numeric http code which should be added to 
			error reports that are sent to user's or clients.
		@input details (default=None): Details describing the error. Added to reports
			and log entries.
	'''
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
	if include_message: edetails = (err.message, ) + edetails
	return '\n'.join([unicode(s) for s in edetails if s is not None])


def operation_error(err, response, err_traceback=None):
    ''' Return JSON encoded error message to user

    	@input err (OperationError instance): operation error instance which
    		which should be used as the basis of the user error reoprt
    	@input response (dictionary): Dictionary object which will be
    		serialized to JSON 
    	@input err_traceback (default=None): An optional string containing a traceback
    		that can be added to the error report.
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