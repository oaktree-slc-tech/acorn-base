// Guru Labs Base - Django Admin Helper Methods
var GuruLabsAdmin = GuruLabsAdmin || {
	Models: {},
	Collections: {},
	Views: {},
};

GuruLabsAdmin.setupNotifications = function(options) {
	// Initialize Noty notifications

	options = options || {};
	_.defaults(options, {
		layout: 'bottom',
		theme: 'defaultTheme',
		type: 'information',
		dismissQueue: true,
		template: '<div class="noty_message">'
			+ '<span class="noty_text"></span>'
			+ '<div class="noty_close"></div></div>',
		callback: {
			onShow: function() {},
			afterShow: function() {},
			onClose: function() {},
			afterClose: function() {},
		},
		animation: {
			open: {height: 'toggle',},
			close: {height: 'toggle'},
			easing: 'swing',
			speed: 350 // opening and closing animation speed
		},
		timeout: false,
		force: true,
		modal: false,
		closeWith: ['click', 'dblclick'],
		buttons: false,
	});
	$.noty.defaults = options;
}

GuruLabsAdmin.userNotification = function(usermessage, options) {
	// Convenience function used for displaying on-screen notifications

	// @input options (default={}): JavaScript object of Noty options which
	//	can be used to control the appearance and behavior of a notification
	options = options || {};
	_.defaults(options, { text : usermessage, });
	noty(options);
}