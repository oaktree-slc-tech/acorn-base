// Backbone.js view classes used with the Django admin

var AdminFormView = Backbone.View.extend({
	// Backbone.js view which can be used to load form data into a Backbone.js model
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