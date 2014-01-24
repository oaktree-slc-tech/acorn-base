// Backbone.js view classes used with the Django admin

var AdminFormView = Backbone.View.extend({
	// Backbone.js view which can be used to load form data into a Backbone.js model
	
	// View properties
	form_fieldnames: undefined,
	form_trackchanges: undefined,
	
	initialize: function(options) {
		// Form options
		this.form_fieldnames = options.form_fieldnames;
		this.form_trackchanges = options.form_trackchanges;
		// Load existing form data
		if (!_.isUndefined(this.form_fieldnames)) this.loadFormData();
	},
	
	loadFormData: function() {
		var mview = this;
		// Load data from the form
		_.each(this.form_fieldnames, function(fieldname) {
			var fcontrol = mview.$('[name='+fieldname+']');
			mview.model.set(fieldname, fcontrol.val());
			if (mview.form_trackchanges) mview.trackFormChange(fieldname, fcontrol);
		});
	},
	
	trackFormChange: function(fieldname, fcontrol) {
		var vmodel = this.model;
		fcontrol.on('change', function(event){
			vmodel.set(fieldname, fcontrol.val());
		});
	},

});

var AdminPageView = Backbone.View.extend({
	// Backbone.js view used to control major page events
	
	$apiref: undefined,
	$save_: undefined,
	$save_addanother: undefined,
	$save_continue: undefined,

	errormessage_save: 'Unable to save changes. Please see the error descriptions for more information.',

	template_formerror: undefined,
	
	initialize: function(options) {
		
		// Model options
		this.$apiref = options.apiref;
		this.template_formerror = options.template_formerror;

		// UI references
		this.$save_ = this.$('[name=_save]');
		this.$save_addanother = this.$('[name=_addanother]');
		this.$save_continue = this.$('[name=_continue]');
		if (!_.isUndefined(this.$apiref)) {
			this.model.set('id', this.$apiref.attr('rid'));
		}
		
		// Events
		this.listenTo(this.model, 'error:form', this.formErrors.bind(this));
		this.listenTo(this.model, 'sync', this.clearFormErrors.bind(this));
	},
	
	events: {
		'click [name=_save]' : 'saveModel',
		'click [name=_addanother]' : 'saveModel',
		'click [name=_continue]' : 'saveModel',
	},
	
	saveModel: function(e) {
		// Save the model
		e.preventDefault();
		var adminpage_view = this;
		this.model.save(this.model.changedAttributes(), {
			error: function(model, xhr, options) {
				model.trigger('error:form', xhr.responseJSON);
				adminpage_view.errorMessage(adminpage_view.errormessage_save);
			}
		});
	},

	clearFormErrors: function() { this.$('.errorlist').remove(); },

	formErrors: function(server_response) {
		var adminpage_view = this;
		
		// Notify the user of field errors
		if (_.has(server_response, 'errors')) {
			var form_errors = server_response.errors;
			// Clear any previous errors
			adminpage_view.clearFormErrors();
			// Compile error list html, append to DOM
			_.each(form_errors, function(error_list, field_name){
				if (_.isFunction(adminpage_view.template_formerror)) {
					// Compile using the form error template
					var error_html = adminpage_view.template_formerror({
						'field_name' : field_name,
						'errors' : error_list
					});
					// Locate field in DOM, add error list before
					var field_control = adminpage_view.$('[name='+field_name+']').before(error_html);
				}
			});
		}
	},

	errorMessage: function(error_message) {
		this.trigger('error', error_message, {'type' : 'error'});
	}

});;