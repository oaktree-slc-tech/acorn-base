// Backbone.js classes used for managing Guru Labs toggle switches

// Global Variables and Data Structures
GuruLabs.toggleswitch_classname = '.guru-switch'

// Helper Methods
GuruLabs.toggleswitch_fieldnames = function(mform, toggleswitch_classname) {
	// 	Return an array of fieldnames from a form.
	// 	@input mform (jQuery element reference): The form (or form fieldset) that should
	//		be searched for form elements. Only children of "mform" will be searched.
	//	@input toggleswitch_classname (default=GuruLabs.toggleswitch_classname):
	//		The selector string which should be used to search for toggle switch controls.
	//		By default, it will use the selector string defined in the global variable
	//		GuruLabs.toggleswitch_classname (the same value used to initialize the
	//		GuruLabs.Views.ToggleSwitchManager).
	var fnames = [];
	toggleswitch_classname = toggleswitch_classname || GuruLabs.toggleswitch_classname;
	if (_.isUndefined(mform)) throw new Error('Please provide a reference to a valid '
		+ 'jQuery form element');
	mform.find(toggleswitch_classname).each(function() {
		var mcontrol = $(this);
		var fname = mcontrol.find('input').first().attr('name');
		if (!_.isUndefined(fname)) fnames.push(fname);
	});
	return fnames;
}

// Toggle Switch Manager View Classes

GuruLabs.Views.ToggleSwitchManager = GuruLabs.Views.BaseView.extend({
	// ToggleSwitchManager: Used to initialize toggle switches

	toggleswitch_container_classname: GuruLabs.toggleswitch_classname,	// Class name for toggle container

	form_loaddata: true,	// Whether the data should be loaded from the view
	form_trackchanges: true,	// Whether the view should track switch changes

	toggleswitch_fieldnames: [], // Fieldnames used to instantiate toggleswitch widgets

	initialize: function(options) {
		options = options || {};
		var mview = this;
		
		// View options
		_.defaults(options, _.extend({}, 
			_.pick(this, 'form_loaddata', 'form_trackchanges', 'toggleswitch_fieldnames')));
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.toggleswitch_fieldnames = options.toggleswitch_fieldnames;

		// Initialize toggle switch views
		_.each(this.toggleswitch_fieldnames, this.initToggleSwitch.bind(this));
	},

	initToggleSwitch: function(fieldname) {
		// Toggle switch container
		var taskswitch_container = this.$('[name='+fieldname+']')
			.parents(this.toggleswitch_container_classname);
		var taskswitch_view = new GuruLabs.Views.ToggleSwitchView({
			fieldname: fieldname,
			model: this.model,
			el: taskswitch_container,
			form_loaddata: this.form_loaddata,
			form_trackchanges: this.form_trackchanges,
		});
	},

});


GuruLabs.Views.ToggleSwitchView = GuruLabs.Views.BaseView.extend({
	// ToggleSwitchView: Used to track changes in Guru Labs toggle switches

	fieldname: undefined,		// Model field name

	form_loaddata: true,		// Whether data values should be loaded form the form
	form_trackchanges: true,	// Whether the view should track switch changes

	initialize: function(options) {
		options = options || {};
		var mview = this;

		// View options
		_.defaults(options, _.extend({},
			_.pick(this, 'form_loaddata', 'form_trackchanges')));
		this.fieldname = options.fieldname;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;

		if (this.form_loaddata) this.loadFormData();
	}, 

	loadFormData: function() {
		if (_.isUndefined(this.fieldname)) throw new Error('Fieldname for the view is not defined');
		this.model.attributes[this.fieldname] = this.$('input[type=radio]:checked').val();
		if (this.form_trackchanges) this.trackFormChange();
	},

	trackFormChange: function(fieldname, fcontrol) {
		var mview = this;
		this.$el.on('change', 'input[type=radio]', function(event){
			var control = $(this);
			mview.model.set(mview.fieldname, control.val());
		});
	},

});