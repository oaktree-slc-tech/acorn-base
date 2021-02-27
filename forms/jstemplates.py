import six, logging, json, traceback

from django.forms.boundfield import BoundField
from django.utils.html import mark_safe

logger = logging.getLogger(__name__)


class JavaScriptMicroTemplateBoundField(BoundField):
	'''	Renders form widgets as HTML microtemplates that can be used for client-side JavaScript rendering

		@property jstemplate_field_value (str): The template string which should be used for generating
			the field value. Will be merged with a dictionary that contains the field name and the field's
			data value.
	'''

	jstemplate_field_value = '<%- data.{name} %>'
	jstemplate_field_prefix = '<%- data.cid %>'
	
	def __init__(self, field, name, *args, **kwargs):
		self.jstemplate_field_value = kwargs.pop('jstemplate_field_value', self.jstemplate_field_value)
		super(JavaScriptMicroTemplateBoundField, self).__init__(field, name, *args, **kwargs)

	def value(self, *args, **kwargs):
		'''	Create a JavaScript microtemplate for rendering the field value
		'''
		fieldvalue = super(JavaScriptMicroTemplateBoundField, self).value(*args, **kwargs)
		return mark_safe(self.jstemplate_field_value.format(name=self.name, value=fieldvalue))

	@property
	def auto_id(self):
		'''	Create an ID for the field
		'''
		return mark_safe('{prefix}-{name}'.format(prefix=self.jstemplate_field_prefix, name=self.name))