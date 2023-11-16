import os, sys, logging
from django.dispatch import Signal
import django

django_version = django.get_version()

#Signal function "providing_args" was removed in v4.0, this keeps backwards compatibility
if django_version >= "4.0.0":
    pre_command = Signal(["args", "kwargs"])
    post_command = Signal(["args", "kwargs", "outcome"])
else:
    pre_command = Signal(providing_args=["args", "kwargs"])
    post_command = Signal(providing_args=["args", "kwargs", "outcome"])
