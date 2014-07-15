// Backbone.js view classes used with the Django admin
var GuruLabsAdmin = GuruLabsAdmin || _.clone(GuruLabs.namespace_structure);

GuruLabsAdmin.Views.AdminFormView = GuruLabs.Views.FormView.extend({
	// Backbone.js view which can be used to load Django admin 
	// form data into a Backbone.js model
	
});

GuruLabsAdmin.Views.AdminPageView = GuruLabs.Views.BaseView.extend({
	// 	Backbone.js view used to control major page events: Save model, save and add another,
	// 	save and continue editing, etc. It handles submission of the model to the server,
	// 	showing validation errors to the user, and redirection of the browser once an event
	// 	has finished processing.

	//	@signal 'model save:prep': Signal triggered on the view's model after the "save"
	//		button is pressed, but before content is sent to the server for sync.
	
	indexurl: undefined,
	datachange: false,

	successmessage_save: 'Your changes have been saved',
	errormessage_save: 'Unable to save changes. Please see the error descriptions '
		+ 'for more information.',
	unsaved_changes_message: 'There are changes which have not been saved. '
		+ 'Are you sure you want to leave?',

	template_formerror: undefined,
	
	initialize: function(options) {
		options = options || {};
		var mview = this;
		_.defaults(options, _.extend({}, _.pick(this, 
			'successmessage_save', 'errormessage_save', 'unsaved_changes_message')));
		
		// Options
		this.indexurl = options.indexurl;
		this.template_formerror = options.template_formerror;
		this.successmessage_save = options.successmessage_save;
		this.errormessage_save = options.errormessage_save;
		this.unsaved_changes_message = options.unsaved_changes_message;
		
		// Events
		this.listenTo(this.model, 'error:form', this.formErrors.bind(this));
		this.listenTo(this.model, 'sync', this.clearFormErrors.bind(this));
		this.listenTo(this.model, 'change', this.dataChange.bind(this));
		this.listenTo(this.model, 'sync', this.clearDataChange.bind(this));

		// Check for unsaved data before unloading the page
		$(window).on('beforeunload', function() {
			if ((mview.model.changedAttributes()) | (mview.datachange)) {
				return mview.unsaved_changes_message
			}
		});
	},
	
	events: {
		'click [name=_save]' : 'saveModel',
		'click [name=_addanother]' : 'saveModel',
		'click [name=_continue]' : 'saveModel',
	},

	dataChange: function() { this.datachange = true; },
	clearDataChange: function() { this.datachange = false },
	
	saveModel: function(e) {
		// Save the model
		e.preventDefault();
		var adminpage_view = this;
		var etarget = $(e.target);
		var toindex = function() {
			// Redirect to index page if "save button was clicked"
			if (etarget.attr('name') == '_save') adminpage_view.navigateToIndex();
		}
		// Check if model fields have changed
		if ((!this.model.changedAttributes()) & (!this.datachange)) toindex(); 
		else {
			var mchanges = {}
			if (this.model.changedAttributes()) mchanges = this.model.changedAttributes();
			this.model.trigger('save:prep');
			this.model.save(mchanges, {
				error: function(model, xhr, options) {
					model.trigger('error:form', xhr.responseJSON);
					adminpage_view.errorMessage(adminpage_view.errormessage_save);
				},
				success: function(model, response, options) {
					// Add model attributes from server
					if (_.has(response, 'href-update')) adminpage_view.model.updateurl = response['href-update']
					if (_.has(response, 'id')) adminpage_view.model.set('id', response.id);
					adminpage_view.model.trigger('sync:response', response)
					// Notify user that the model was saved and redirect to index
					adminpage_view.userMessage(adminpage_view.successmessage_save, {
						type : 'success',
						callback: {
							// Redirect to home page after save
							afterShow: function() { toindex(); },
						}
					});
				},
			});
		}
	},

	navigateToIndex: function() {
		var rurl = '../';
		if (!_.isUndefined(this.indexurl)) rurl = this.indexurl;
		window.location.href = rurl;
	},

	clearFormErrors: function() { this.$('.errorlist').remove(); },

	formErrors: function(server_response) {
		// Append form errors 
		var adminpage_view = this;
		if (_.isObject(server_response)) {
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
						var field_control = adminpage_view.$('[name='+field_name+']')
							.before(error_html);
					}
				});
			}
		}
	},

});;