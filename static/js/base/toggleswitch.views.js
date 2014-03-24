// Backbone.js classes used for managing Guru Labs toggle switches
var GuruLabs = GuruLabs || {
	Models: {},
	Collections: {},
	Views: {}
}

GuruLabs.Views.ToggleSwitchManager = GuruLabs.Views.BaseView.extend({
	// ToggleSwitchManager: Used to initialize toggle switches

	toggleswitch_container_classname: '.guru-switch',	// Class name for toggle container

	form_loaddata: true,	// Whether the data should be loaded from the view
	form_trackchanges: true,	// Whether the view should track switch changes

	toggleswitch_fieldnames: [], // Fieldnames used to instantiate toggleswitch widgets

	initialize: function(options) {
		options = options || {};
		var mview = this;
		
		// View options
		_.defaults(options, _.extend(this.odefaults, 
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
		_.defaults(options, _.extend(this.odefaults,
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