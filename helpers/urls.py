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
from six.moves import html_parser

from django.conf import settings
from django.contrib.sites.models import Site

from django.utils.html import urlize
from django.contrib.sites.shortcuts import get_current_site

from .base import gsetting
from ..errors import ConfigurationError
from .utils.urls import build_url, merge_url_querystring


class HtmlLinkParser(html_parser.HTMLParser):
  ''' Parse an HTML block and extract all links located within a tags
  '''
  link_tag = 'a'
  link_attr = 'href'

  def __init__(self, *args, **kwargs):
    self.link_tag = kwargs.pop('link_tag', self.link_tag)
    self.link_attr = kwargs.pop('link_attr', self.link_attr)
    html_parser.HTMLParser.__init__(self, *args, **kwargs)
    self.links = []

  def handle_starttag(self, tag, attrs):
    if tag == self.link_tag:
      for attr_name, attr_value in attrs:
        if attr_name == self.link_attr:
          self.links.append(attr_value)


def html_extract_urls(text):
  ''' Extract all URLs from an input text. Works on both plain-text, markdown, and html.
    Procedure: Convert all URLs to a tags (via django.utils.html.urlize) and parse the
    resulting HTML in order to extract links.

    @returns list of URLs
  '''
  link_parser = HtmlLinkParser()
  link_parser.feed(urlize(text))
  return link_parser.links


def fetch_site_scheme():
  ''' Return the scheme fot the current site of the installation
  '''
  scheme = getattr(settings, 'SITE_CONNECT_SCHEME', '')
  if not scheme:
    raise ConfigurationError('No connection scheme was provided as part of '
      + 'the unsigned  URL and no SITE_CONNECT_SCHEME is specified as '
      + 'part of the site configuration')
  return scheme


def fetch_site_netloc(site_model=Site, request=None):
  ''' Return the network location of the site from the current site of the installation
  '''
  csite = get_current_site(request) if request else site_model.objects.get_current()
  netloc = csite.domain
  if getattr(settings, 'SITE_CONNECT_PORT', None):
    netloc = ':'.join((netloc, getattr(settings, 'SITE_CONNECT_PORT')))

  return netloc


def site_fullurl(resource_url='',
    fetch_site_scheme=fetch_site_scheme, fetch_site_netloc=fetch_site_netloc,
    match_site_scheme=gsetting("SITE_CONNECT_MATCH_SITE_SCHEME"),
    match_site_netloc=gsetting("SITE_CONNECT_MATCH_SITE_NETLOC"), request=None):
  ''' Check the resource url to ensure that it is a fully qualified resource url
    with a connection scheme and domain. If the URL does not contain the needed
    information, it will be taken from the connection scheme (SITE_CONNECT_SCHEME)
    specified in the site settings, the domain which the site is linked to in the
    the Django sites framework, and the connection port listed in the settings
    (SITE_CONNECT_PORT).

    When called without a resource URL, it returs the fully qualified domain name
    of the website.

    @input resource_url (default=''): URL of the resource that should be checked.
    @input fetch_site_scheme (callable, default=fetches site scheme from configuration):
      Callable function used to retrieve the site scheme of the installation.
    @input fetch_site_netloc (callable, default=fetches site scheme from django.contrib.sites):
      Callable function used to retrieve the network location of the current site.
    @input match_site_scheme (bool, default=retrieved from SITE_CONNECT_MATCH_SITE_SCHEME
      in settings.py): Checks the input site scheme to ensure that it matches the value
      returned by fetch_site_scheme() for resources that include the domian
      of fetch_site_netloc(). When True and if there is a mismatch, the value from
      fetch_site_scheme() will be used.
    @input match_site_netloc (bool, default=retrieved from SITE_CONNECT_MATCH_NETLOC
      in settings.py): Checks the input site network location to ensure that it matches
      the value returned by fetch_site_netloc(). When True and if there is a mismatch,
      the value from fetch_site_netloc() will be used.
  '''
  # Parse URL to components
  durl = urlparse.urlparse(resource_url)

  # Check for URL connection scheme, read from settings if not provided
  if not durl.scheme: scheme = fetch_site_scheme()
  else: scheme = durl.scheme

  # Check for connection domain, read from sites framework if not provided
  if not durl.netloc: netloc = fetch_site_netloc(request=request)
  else: netloc = durl.netloc

  # Check that Site Network Location matches for resources from current domain
  if match_site_netloc and (netloc or '').split(":")[0] in fetch_site_netloc(request=request) \
    and netloc != fetch_site_netloc(request=request):
    netloc = fetch_site_netloc(request=request)

  # Check that Site Scheme matches for resources from current domain
  if match_site_scheme and netloc == fetch_site_netloc(request=request) and scheme != fetch_site_scheme():
    scheme = fetch_site_scheme()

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