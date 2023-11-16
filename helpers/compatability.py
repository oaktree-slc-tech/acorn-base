import django
if django.VERSION[0] >= 4:
	from django.utils.http import url_has_allowed_host_and_scheme as is_safe_url
else: from django.utils.http import is_safe_url

from django.core.exceptions import PermissionDenied, ObjectDoesNotExist
from django.views.defaults import page_not_found, permission_denied, bad_request

from .base import gsetting

# Backwards compatability imports for URL resolvers
if django.VERSION >= (1, 11):
	from django.urls import reverse, NoReverseMatch
else:
	from django.core.urlresolvers import reverse, NoReverseMatch


def guru_page_not_found(request, err=None):
	'''	Compatability view which wraps the built-in page_not_found method.

		@input request (WSGI request instance)
		@input err (DoesNotExist error instance or None)
	'''
	err = err or ObjectDoesNotExist()
	return page_not_found(request, err) if (django.VERSION[0] >= 2 or (django.VERSION[0] >= 1 and django.VERSION[1] >= 9)) \
		else page_not_found(request)


def guru_permission_denied(request, err=None):
	'''	Compatability view which wraps the built-in permission_denied method.

		@input request (WSGI request instance)
		@input err (error instance or None)
	'''
	err = err or PermissionDenied()
	return permission_denied(request, err) if (django.VERSION[0] >= 2 or (django.VERSION[0] >= 1 and django.VERSION[1] >= 11)) \
		else permission_denied(request)


def guru_bad_request(request, err=None):
	'''	Compatability view which wraps the built-in bad_request method.

		@input request (WSGI request instance)
		@input err (error instance)
	'''
	err = err or Exception()
	return bad_request(request, err) if (django.VERSION[0] >= 2 or (django.VERSION[0] >= 1 and django.VERSION[1] >= 11)) \
		else bad_request(request)


def guru_user_authenticated(user):
	'''	Check to see if the user is authenticated. If Django 1.11 and earlier, the value is accessed
		as a method. For Django 2.0 and greater, it is accesed as a property
	'''
	return user.is_authenticated if django.VERSION >= (2, 0) else user.is_authenticated()


def guru_is_safe_url(url, allowed_hosts=None, require_https=False):
	'''	Return True if the URL is a safe rdirection (e.g., it doesn't point to a different host 
		and uses a safe scheme).
	'''
	return is_safe_url(url, allowed_hosts, require_https=require_https)


def guru_is_ajax(request, *args, **kwargs):
	'''	Test the provided request to determine if it is "AJAX" (XMLHttpRequest)
	'''
	return request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest'
 