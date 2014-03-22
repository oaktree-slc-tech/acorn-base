#! Guru Labs Helper Methods and Decorators
import os, random, string, datetime, json, calendar, traceback, urlparse
from functools import wraps

from django.conf import settings
from django.contrib.sites.models import Site

from django.http import HttpResponse, HttpResponseBadRequest

from django.utils.decorators import method_decorator

from .errors import OperationError, AuthError, ConfigurationError, \
	ConnectionError, ParseError, operation_error

import guru.apisettings


POSITIVE = ('true', 'yes', 'affirmative', 'yup',)


def gsetting(name, default=None): return getattr(settings, name, default)


def unixtimestamp(dateobj): return calendar.timegm(dateobj.utctimetuple())


def create_token(token_length, token_chars=string.ascii_letters+string.digits):
	'''Generate a random token of the specified length from the supplied characters'''
	return ''.join(random.choice(token_chars) for x in range(token_length))


def site_fullurl(resource_url):
	''' Check the resource url to ensure that it is a fully qualified resource url
		with a connection scheme and domain. If the URL does not contain the needed
		information, it will be taken from the connection cheme (SITE_CONNECT_SCHEME)
		specified in the site settings, the domain which the site is linked to in the
		the Django sites framework, and the connection port listed in the settings
		(SITE_CONNECT_PORT).

		@input resource_url: URL of the resource that should be checked
	'''

	# Parse URL to components
	durl = urlparse.urlparse(resource_url)
	# Check for URL connection scheme, read from settings if not provided
	if not durl.scheme:
		scheme = getattr(settings, 'SITE_CONNECT_SCHEME', '')
		if not scheme:
			raise ConfigurationError('No connection scheme was provided as part of '
				+ 'the unsigned  URL and no SITE_CONNECT_SCHEME is specified as '
				+ 'part of the site configuration')
	else: scheme = durl.scheme

	# Check for connection domain, read from sites framework if not provided
	if not durl.netloc:
		csite = Site.objects.get_current()
		netloc = csite.domain
		if getattr(settings, 'SITE_CONNECT_PORT', None):
			netloc = ':'.join((netloc, getattr(settings, 'SITE_CONNECT_PORT')))
	else: netloc = durl.netloc

	return urlparse.urlunparse((scheme, netloc, durl.path, '', '', ''))


def convert2int(value):
	'''Convert value to an integer'''
	
	# Convert value to integer
	if type(value) == int: pass
	else: value = int(value)
	
	# Verify conversion
	if type(value) != int:
		raise OperationError('Unable to convert object to integer',
			error_code='incomplete-operation',
			user_message='Unable to convert the value to an integer',
			http_code=409)

	return value


def str2bool(boolval):
	'''Convert the string value to an integer'''
	if boolval.lower() in POSITIVE: return True
	return False


def file_identifer(filename, length=10, gprefix='guru'):
	'''Creates a semi-randomized filename that can be used when uploading files
		to prevent over-writing files uploaded by different users.
		Returns both the random file identifier and the modified filename.
		Preserves the file extension.'''
	
	prefix = ''.join(random.choice(string.ascii_letters) for i in range(length))
	fext = os.path.splitext(filename)
	return prefix, '.'.join((gprefix,
		datetime.datetime.utcnow().strftime(settings.UPLOADS_DATETIME),
		prefix, fext[1].strip('.')))


def parse_request(request_content):
	'''Attempt to parse a request body to a JSON object'''

	try:
		json_object = json.loads(request_content)
		return json_object
	except:
		raise ParseError('Unable to parse JSON request',
			error_code=guru.apisettings.API_JSON_PARSE_ERROR,
			user_message='Unable to parse request')


def operation_results(response, status, operation=None):
	'''Return operation status'''
	if operation: response[guru.apisettings.API_OP] = operation
	response[guru.apisettings.API_STATUS] = status
	return HttpResponse(json.dumps(response))


def modeladmin_readonly_fields(modeladmin, request):
	'''Look at request data and either return the rest_readonly_fields (for AJAX/REST API requests)
		or the readonly_fields (for standard requests)'''

	if getattr(request, 'rest_api', None) or request.is_ajax():
		return getattr(modeladmin, 'rest_readonly_fields', modeladmin.readonly_fields)
	return modeladmin.readonly_fields


# Class decorators
class classproperty(object):
	''' Decorator function which can be used to declare properties on a class,
		rather than on specific instances of the class.
	'''
	def __init__(self, getter): self.getter = getter
	def __get__(self, instance, owner): return self.getter(owner)


# View Decorators

def report_operation_errors(logmodel=None):
	'''View decorator that can be used to create '''

	def decorator(view):

		def _view(request, *args, **kwargs):
			oresponse = {}

			try: return view(request, *args, **kwargs)
			except OperationError as err: return operation_error(err, oresponse, logmodel=logmodel)
			except Exception as err:
				return operation_error(OperationError(err.message), oresponse, logmodel=logmodel)

		return wraps(view)(_view)

	return decorator


# Background Task Decorators

def background_task_operation_errors(logmodel=None):

	def decorator(task):

		def _task(*args, **kwargs):
			# Try to run background task
			try: return task(*args, **kwargs)
			except OperationError as err:
				print err
				if logmodel:
					logmodel.error(unicode(err), 
						details=err.details if not None else traceback.format_exc())
			except Exception as err:
				print err
				if logmodel:
					logmodel.error(unicode(err), details=traceback.format_exc())

		return wraps(task)(_task)

	return decorator
