import os, logging
from ..helpers import gsetting
from .. import apisettings as gapicodes


def init_management_logging(logformat=gsetting('MANAGEMENT_LOG_FORMAT') or gapicodes.MANAGEMENT_LOG_FORMAT,
	datefmt=gsetting('DATESTRING_FORMAT') or gapicodes.DATESTRING_FORMAT,
	level=gsetting('LOG_LEVEL_CONSOLE') or gapicodes.MANAGEMENT_LOG_LEVEL):
	'''	Initialize management script logging
		@input format (str, default=settings.MANAGEMENT_LOG_FORMAT or gapicodes.MANAGEMENT_LOG_FORMAT)
			Log message format
		@input datefmt (str, default=settings.DATESTRING_FORMAT or gapicodes.DATESTRING_FORMAT):
			Date formatting for the log message
		@input level (str, default=gsetting('LOG_LEVEL_CONSOLE') or gapicodes.MANAGEMENT_LOG_LEVEL)
	'''
	return {'format': logformat, 'datefmt': datefmt, 'level': level}