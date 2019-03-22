import os, sys, logging
from django.dispatch import Signal


pre_command = Signal(providing_args=["args", "kwargs"])
post_command = Signal(providing_args=["args", "kwargs", "outcome"])
