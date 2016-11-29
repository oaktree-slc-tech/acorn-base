import django
from django.views.defaults import page_not_found


def guru_page_not_found(request, err=None):
	'''	Compatability view which wraps the built-in page_not_found method.

		@input request (WSGI request instance)
		@input err (DoesNotExist error instance or None)
	'''
	return page_not_found(request, err) if (django.VERSION[0] >= 1 and django.VERSION[1] >= 9) \
		else page_not_found(request)