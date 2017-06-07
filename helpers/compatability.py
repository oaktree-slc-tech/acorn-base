import django
from django.core.exceptions import PermissionDenied, ObjectDoesNotExist
from django.views.defaults import page_not_found, permission_denied


def guru_page_not_found(request, err=None):
	'''	Compatability view which wraps the built-in page_not_found method.

		@input request (WSGI request instance)
		@input err (DoesNotExist error instance or None)
	'''
	err = err or ObjectDoesNotExist()
	return page_not_found(request, err) if (django.VERSION[0] >= 1 and django.VERSION[1] >= 9) \
		else page_not_found(request)


def guru_permission_denied(request, err=None):
	'''	Compatability view which wraps the built-in permission_denied method.

		@input request (WSGI request instance)
		@input err (error instance or None)
	'''
	err = err or PermissionDenied()
	return permission_denied(request, err) if (django.VERSION[0] >= 1 and django.VERSION[1] >= 11) \
		else permission_denied(request)