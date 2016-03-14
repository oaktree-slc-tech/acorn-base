#! Guru Labs Helper Methods and Decorators
import sys, os, random, re, string, datetime, json, calendar, \
	traceback, logging, json, codecs, pprint, six

if getattr(sys.version_info, 'major', sys.version_info[0]) > 2:
	from urllib.parse import urlparse
else:
	import urlparse

from functools import wraps
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.sites.models import Site

from django.http import HttpResponse, HttpResponseBadRequest

from django.utils.decorators import method_decorator

from ..errors import OperationError, AuthError, ConfigurationError, \
	ConnectionError, ParseError, operation_error
from .. import apisettings as gapicodes
from .. import auth as guru_auth

from .base import gsetting, gextend, assignproperty, assignkey, each, pick, omit
from .siteapi import guruapi_site_credentials, guruapi_data_signature
from .crypto import hmac_signature
from .urls import required

from .utils.conversion import str2bool
from .utils.general import create_token, detect_str_encoding_by_bom, open_unicode_file, re_newlines_tabs
from .utils.conversion import POSITIVE, str2bool, decimal2hexstr, \
	hex2rgb, rgb2hex, \
	kb2byte, byte2kb, mb2byte, byte2mb, gb2byte, byte2gb
from .utils.decorators import classproperty

logger = logging.getLogger(__name__)



def pformat(gobject, template_dict='{\n\t%s\n}', template_list='[\n\t%s\n]', template_tuple='(\n\t%s\n)',
		template_separator='\n\t', template_keval='%s: %s,'):
	'''	Create a "pretty" string representation of an object. Works with dictionaries, tuples, and lists.
	'''
	if not isinstance(gobject, (list, tuple, dict)):
		raise OperationError('Unable to create pretty string representation of object, invalid type: %r' % type(gobject))
	# Format dictionary
	if isinstance(gobject, dict):
		return template_dict % template_separator.join(
			template_keval % (pprint.pformat(key), pprint.pformat(val)) for key, val in six.iteritems(gobject))
	if isinstance(gobject, (tuple, list)):
		template_out = template_list if isinstance(gobject, list) else template_tuple
		return template_out % template_separator.join(pprint.pformat(val) for val in gobject)


def unixtimestamp(dateobj): return calendar.timegm(dateobj.utctimetuple())


def site_fullurl(resource_url=''):
	''' Check the resource url to ensure that it is a fully qualified resource url
		with a connection scheme and domain. If the URL does not contain the needed
		information, it will be taken from the connection cheme (SITE_CONNECT_SCHEME)
		specified in the site settings, the domain which the site is linked to in the
		the Django sites framework, and the connection port listed in the settings
		(SITE_CONNECT_PORT).

		When called without a resource URL, it returs the fully qualified domain name
		of the website.

		@input resource_url (default=''): URL of the resource that should be checked.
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

	return urlparse.urlunparse((scheme, netloc, durl.path, durl.params, durl.query, durl.fragment))


CONVERT2INT_EMSG = 'Unable to convert object to integer'


def convert2int(value):
	''' Convert value to an integer
	'''
	# Convert value to integer
	if type(value) == int: pass
	else:
		try: value = int(value)
		except Exception as err:
			raise OperationError(CONVERT2INT_EMSG, error_code=gapicodes.API_OP_ERROR,
				user_message=CONVERT2INT_EMSG, http_code=409, 
				details='Error: %s\n\nTraceback: %r' % (str(err), traceback.format_exc()))
	
	# Verify conversion
	if type(value) != int:
		raise OperationError(CONVERT2INT_EMSG, error_code=gapicodes.API_OP_ERROR,
			user_message=CONVERT2INT_EMSG, http_code=409)

	return value


def int2str(sint, digits=0):
	'''	Convert an integer to a string
		@input sint (int): Integer to convert to string
		@input digits (int, defaul=0, no digit padding): Minimum number of digits for which 
			the value should be padded. The default is 0 (no padding). Examples: 2 digits of
			padding 01, three digits of padding 001, four digits of padding 0001.
		@returns str
	'''
	return str(sint).zfill(digits)


def datetime2str(dateobject, datetime_format=None):
	'''	Convert a datetime object to a string, uses the project DATETIME_FORMAT setting
		by default with a fallback to the ISO datetime string format specified in guru/apisettings
		if the DATETIME_FORMAT global is not defined in the Django settings module.
		@input dateboject (datetime.datetime): Datetime object to be converted to string
	'''
	# Date/time format
	if not datetime_format:
		datetime_format = gsetting('DATESTRING_FORMAT', None) if gsetting('DATETIME_FORMAT', None) \
			else gapicodes.DATESTRING_FORMAT
	if isinstance(dateobject, (datetime.datetime, datetime.date)):
		return dateobject.strftime(datetime_format)
	raise TypeError('Unable to convert dateboject to string, wrong type')


def str2datetime(datestr, datetime_format=None):
	'''	Convert a date/time string to a datetime object. Uses the project DATETIME_FORMAT setting
		by a default with a fallback to the ISO datetime string format specified in guru/apisettings
		if the DATETIME_FORMAT global is not defined in the Django settings module.

		@input datestr (str)
	'''
	# Date/time format
	if not datetime_format:
		datetime_format = gsetting('DATESTRING_FORMAT', gapicodes.DATESTRING_FORMAT)
	
	# Convert the object using the provided datetime
	try: return datetime.datetime.strptime(datestr, datetime_format)

	# Unable to convert with provided datetime, try other datetime formats
	except ValueError:
		datetime_formats = tuple(set(gapicodes.GURU_DATESTRING_FORMATS + (gsetting('DATETIME_FORMAT'),) \
			+ gsetting('DATETIME_INPUT_FORMATS', tuple())))
		for datetime_format in datetime_formats:
			try: return datetime.datetime.strptime(datestr, datetime_format)
			except ValueError: pass
		
		raise ValueError('Unable to convert time data %s to datetime object. Formats: %s'
			% (datestr, ', '.join(datetime_formats)))


def str2date(datestr, datetime_format=None):
	'''	Convert a date string to a date object. For conversion to datetime objects use str2datetime.
	'''
	d = str2datetime(datestr, datetime_format)
	return datetime.date(d.year, d.month, d.day)


def detect_encoding_by_bom(path, default='utf-8'):
	'''	Attempt to detect the file encoding based on the byte order mark (BOM).
		@input path (path to the file)
	'''
	if not os.path.exists(path):
		raise ValueError('Unable to open file, invalid path: %r' % path)
	with open(path, 'rb') as f:
		raw = f.read(4)

	return detect_str_encoding_by_bom(raw) or default


def file_identifier(filename, length=10, gprefix='guru',
		dateformat=gsetting('FILE_IDENTIFIER_DATETIME_FORMAT') or gapicodes.FILE_IDENTIFIER_DATETIME_FORMAT):
	''' Creates a semi-randomized filename that can be used when uploading files
		to prevent over-writing files uploaded by different users.
		Returns both the random file identifier and the modified filename.
		Preserves the file extension.'''
	
	prefix = ''.join(random.choice(string.ascii_letters) for i in range(length))
	fext = os.path.splitext(filename)
	return prefix, '.'.join((gprefix,
		datetime.datetime.utcnow().strftime(dateformat),
		prefix, fext[1].strip('.')))


def parse_request(request_content):
	'''Attempt to parse a request body to a JSON object'''

	try:
		json_object = json.loads(request_content.decode('utf-8'))
		return json_object
	except:
		raise ParseError('Unable to parse JSON request',
			error_code=gapicodes.API_JSON_PARSE_ERROR,
			user_message='Unable to parse request', 
			details=request_content)


def operation_results(response, status=None, operation=None, badrequest=False, content_type=None):
	'''	Return operation status
		@input response (dict): response data to be serialized to JSON
		@input status (str, default=None): Response to be returned with response
		@input operation (str, default=None): Operation code to be added to response
		@input badrequest (bool, default=False): Toggles the response error code to
			be returned. When true, a 400 status error code is included. When false,
			a 200 status error code is returned.
	'''
	if operation: response[gapicodes.API_OPRESULT] = operation
	if status: response[gapicodes.API_STATUS] = status
	if badrequest: return HttpResponseBadRequest(json.dumps(response, cls=GuruLabsJsonEncoder))
	return HttpResponse(json.dumps(response, cls=GuruLabsJsonEncoder), content_type=content_type)


def modeladmin_readonly_fields(modeladmin, request):
	'''Look at request data and either return the rest_readonly_fields (for AJAX/REST API requests)
		or the readonly_fields (for standard requests)
	'''
	if getattr(request, 'rest_api', None) or request.is_ajax():
		return getattr(modeladmin, 'rest_readonly_fields', modeladmin.readonly_fields)
	return modeladmin.readonly_fields


def user_displayname(user):
	'''	Return the user's full name or the displayname (User model)
	'''
	# Return full name if method call is available
	if callable(getattr(user, 'get_full_name', None)):
		return user.get_full_name() or user.__unicode__()

	# Inspect object properties and return the best displayname match
	if getattr(user, 'name', None): return user.name
	elif getattr(user, 'first_name', None) and getattr(user, 'last_name', None):
		return '%s %s' % (user.first_name, user.last_name)
	elif getattr(user, 'first_name', None): return user.first_name
	elif getattr(user, 'last_name', None): return user.last_name

	# Return username for users where no other properties are available
	return user.username


def encode_request_META_keyname(keyname, prefix='HTTP_'):
	'''	Create a META encoded keyname which might be used to add or remove keys
		from a Django request META dictionary. THe keys are converted to META keys
		by converting all characters to uppercase, replacing any hyphens with underscores,
		and adding a prefix (the default is 'HTTP_') to the name. Example: A header called
		X-Bender would be mapped to the META key 'HTTP_X_BENDER'.

		@input keyname (str): Keyname which is to be encoded to a META compatible variation
		@input prefix (str, default='HTTP_): Prefix which should be added to the meta keyname
		@returns meta_keyname (str)
	'''
	return prefix+keyname.upper().replace('-', '_')


# Helper methods for encoding JSON (encodes datetimes)
class GuruLabsJsonEncoder(json.JSONEncoder):
	'''	Expanded JSON encoder that offers support for both date time objects and decimal values.
		Date time objects are converted to ISO8601 strings. Decimals are converted to floats.
	'''

	datetime_format = gsetting('DATESTRING_FORMAT', None) or gapicodes.DATESTRING_FORMAT

	def default(self, obj):
		''' Encode datetime objects to a string representation
		'''
		if isinstance(obj, (datetime.datetime, datetime.date)):
			return datetime2str(obj, self.datetime_format)
		elif isinstance(obj, Decimal): return float(obj)

		return super(GuruLabsJsonEncoder, self).default(obj)


# Helper methods for testing

def create_testuser(username, password=None, 
		fname='Guru', lname='Admin', email='admin@gurulabs.com',
		staff=False, suser=False, dbcommit=True):
	''' Create a user which appropriate for using in Django automated testing

		@input username : Username for the test user
		@input password (default=random string) : Password for the test user
		@input fname (default='Guru') : User first name
		@input lname (default='Admin') : User last name
		@input email (default='admin@gurulabs.com'): Email for the test user
		@input staff (default=False) : Whether the account should be a staff account
		@input suser (default=False) : Whether the account should be given 
			admin (superuser) access
		@input dbcommit (default=True) : Controls whether the user should be
			saved to the database.

		@returns : user_object, password
	'''
	if password is None: password = create_token(20)
	testuser = User.objects.create(username=username, first_name=fname, last_name=lname,
		is_staff=staff, is_superuser=suser, email=email)
	testuser.set_password(password)
	if dbcommit: testuser.save()
	return testuser, password



# Autocomplete Search Helper Functions

def autocomplete_search_result(result_value, result_label=None, result_description=None, results=None):
	''' Create a results dictionary structure that can be used with Guru frontend autocomplete
		search results views
		@input result_value: Value to be used for the result value
		@input result_label (default=None): Data to be used for the result label
		@input result_description (default=result_label): Data to be used for the result description
		@input results (default={}): Results dictionary to be 
	'''
	if not results: results = {}
	if not result_description: result_description = result_label
	# Add value and label to results
	results.update(dict((keyname, keyval)
		for keyname, keyval in ((gapicodes.API_AUTOCOMPLETE_RESULT_VALUE, result_value), 
			(gapicodes.API_AUTOCOMPLETE_RESULT_LABEL, result_label), 
			(gapicodes.API_AUTOCOMPLETE_RESULT_DESCRIPTION, result_description))
		if keyval))
	return results


def autocomplete_search_result_set(results, response=None):
	'''	Format an RLabs result set for use with Guru frontend autocomplete search results views
		@input results (JSON data): Data which can be encoded as JSON data
		@input response (dictionary, default=None): A dictionary to which the autocomplete results
			attributes will be added
		@returns response with additional attributes
	'''
	if not response: response = {}
	response[gapicodes.API_AUTOCOMPLETE_RESULTS] = results
	return response
