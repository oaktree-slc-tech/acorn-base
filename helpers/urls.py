# URL helper methods
'''
Author: Stephen J. Zabel
License: BSD

This module exposed a helper function for
wrapping views at the urls.py/resolver level

urlpatterns += required(
    login_required,
    patterns('',
        (r'^api/', 
            include(api.urls)),
    )
)
'''
from six.moves.urllib import parse as urlparse
from six import iteritems
from django.conf import settings
from django.contrib.sites.models import Site

from django.utils.html import urlize

from ..errors import ConfigurationError
from .utils.urls import build_url


excluded_keys = ['CONTENT_LENGTH',
                'CONTENT_TYPE',
                'HTTP_ACCEPT',
                'HTTP_ACCEPT_ENCODING',
                'HTTP_ACCEPT_LANGUAGE',
                'HTTP_HOST',
                'HTTP_REFERER',
                'HTTP_USER_AGENT',
                'QUERY_STRING',
                'REMOTE_ADDR',
                'REMOTE_HOST',
                'REMOTE_USER',
                'REQUEST_METHOD',
                'SERVER_NAME',
                'SERVER_PORT']


def site_fullurl(resource_url='', site_model=Site):
  ''' Check the resource url to ensure that it is a fully qualified resource url
    with a connection scheme and domain. If the URL does not contain the needed
    information, it will be taken from the connection cheme (SITE_CONNECT_SCHEME)
    specified in the site settings, the domain which the site is linked to in the
    the Django sites framework, and the connection port listed in the settings
    (SITE_CONNECT_PORT).

    When called without a resource URL, it returs the fully qualified domain name
    of the website.

    @input resource_url (default=''): URL of the resource that should be checked.
    @input site_model (default=django.contrib.sites.models.Site): Model which should
      be used for retrieving the site connection data.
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
    csite = site_model.objects.get_current()
    netloc = csite.domain
    if getattr(settings, 'SITE_CONNECT_PORT', None):
      netloc = ':'.join((netloc, getattr(settings, 'SITE_CONNECT_PORT')))
  else: netloc = durl.netloc

  return build_url(scheme=scheme, netloc=netloc, path=durl.path, 
    params=durl.params, query_params=durl.query, fragment=durl.fragment,
    query_lowercase=False)


def required(wrapping_functions, patterns_rslt):
    '''
    Used to require 1..n decorators in any view returned by a url tree

    Usage:
      urlpatterns = required(func,patterns(...))
      urlpatterns = required((func,func,func),patterns(...))

    Note:
      Use functools.partial to pass keyword params to the required 
      decorators. If you need to pass args you will have to write a 
      wrapper function.

    Example:
      from functools import partial

      urlpatterns = required(
          partial(login_required,login_url='/accounts/login/'),
          patterns(...)
      )
    '''
    if not hasattr(wrapping_functions,'__iter__'): 
        wrapping_functions = (wrapping_functions,)

    return [
        _wrap_instance__resolve(wrapping_functions,instance)
        for instance in patterns_rslt
    ]

def _wrap_instance__resolve(wrapping_functions,instance):
    if not hasattr(instance,'resolve'): return instance
    resolve = getattr(instance,'resolve')

    def _wrap_func_in_returned_resolver_match(*args,**kwargs):
        rslt = resolve(*args,**kwargs)

        if not hasattr(rslt,'func'):return rslt
        f = getattr(rslt,'func')

        for _f in reversed(wrapping_functions):
            # @decorate the function from inner to outter
            f = _f(f)

        setattr(rslt,'func',f)

        return rslt

    setattr(instance,'resolve',_wrap_func_in_returned_resolver_match)

    return instance


# https://docs.djangoproject.com/en/1.10/ref/request-response/#django.http.HttpRequest.META
def add_headers(sig):
    """Add http headers to environment."""
    head = {}
    for (k, v) in iteritems(sig):
        if k not in excluded_keys:
            env_key = 'HTTP_%s' % k.replace('-', '_').upper()
            head.update({env_key: v})

    return head
