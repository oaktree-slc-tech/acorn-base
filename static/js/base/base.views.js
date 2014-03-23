// Backbone.js helper methods and views used to build Backbone.js applications
var GuruLabs = GuruLabs || {
	Models: {},
	Collections: {},
	Views: {},
};


// Helper functions

GuruLabs.model_fieldnames = function(imodel) {
	// Returns an array of field names form the model instance
	return _.without(_.keys(imodel.toJSON()), 'id', 'cid');
}


// Base - Views

GuruLabs.Views.BaseView = Backbone.View.extend({
	// Backbone.js view used as a foundation for other Guru Labs views

	usermessage_notificationtype: 'alert',
	errormessage_notificationtype: 'error',

	removeView: function(options) {
		// Causes a view to fadeout and then removes it from the DOM.
		// 	Calls the view's remove function, which will deactivate listeners and event handlers
		// @input options(object): Options to control how the view is removed
		//		@callback afterFadeout(): Optional function which can be called after a view has
		//			faded from view, but before it is removed from the DOM.
		options = options || {};
		var view = this;
		_.defaults(options, {
			afterFadeout : function() { },
		});
		view.$el.fadeOut(function(){
			if (_.isFunction(options.afterFadeout)) options.afterFadeout();
			view.remove();
		});
	},

	userMessage: function(usermessage, options) {
		options = options || {};
		_.defaults(options, { type: this.usermessage_notificationtype, });
		this.trigger('notification:user', usermessage, options);
	}, 

	errorMessage: function(errormessage, options) {
		options = options || {};
		_.defaults(options, { type: this.errormessage_notificationtype });
		this.trigger('notification:error', errormessage, options);
	}

});

GuruLabs.Views.FormView = GuruLabs.Views.BaseView.extend({
	// Backbone.js view which can be used to load form data into a Backbone.js model

	// @property odefaults: Default parameter values which are added to the model as
	//	part of initialization
	// @property form_fieldnames (default=model field names): Names of fields from 
	//	which form data should be copied into the model
	// @property form_trackchanges (default=true): Preference which controls whether the 
	//	view should track changes to the form field input.
	// @property form_loaddata (default=true): Preference which controls whether the view
	//	should load data from the form

	odefaults: { form_trackchanges: true, form_loaddata: true, },
	form_fieldnames: [],		// The names of fields which to populate with data
	form_trackchanges: true, 	// Whether the view should track changes to form fields
	form_loaddata: true,		// 

	initialize: function(options) {
		options = options || {};
		var mview = this;
		_.defaults(options, _.extend(mview.odefaults, { 
			form_fieldnames: GuruLabs.model_fieldnames(mview.model) // Add model 
		}));
		this.form_trackchanges = options.form_trackchanges;
		this.form_fieldnames = options.form_fieldnames;
		this.form_loaddata = options.form_loaddata;
		if (this.form_loaddata) this.loadFormData()
	}, 

	loadFormData: function(override_data) {
		// Copy form field data to the model. Checks to make sure that a non-default,
		// form value is not already present
		// @input override_data (default=false): Forcibly override the model value with
		//	the form data, even a non-default value is present
		override_data = override_data || false;
		var mview = this;
		_.each(mview.form_fieldnames, function(fieldname){
			var fcontrol = mview.$('[name='+fieldname+']'); // Retrieve HTML control
			mview.model.set(fieldname, fcontrol.val());
			if (mview.form_trackchanges) mview.trackFormChange(fieldname, fcontrol); // Track field changes
		})
	},

	trackFormChange: function(fieldname, fcontrol) {
		// Track form field changes changes 
		// @input fieldname (string): Model field name to which changes should be written
		// @input fcontrol (jQuery element): Form field which should be watched for changes
		var mview = this;
		fcontrol.on('change', function(event) {
			mview.model.set(fieldname, fcontrol.val());
		});
	}, 

});