// Guru Labs Base - Django Admin Helper Methods
var GuruLabsAdmin = GuruLabsAdmin || _.clone(GuruLabs.namespace_structure, { deep: true });
GuruLabsAdmin.api = _.extend(GuruLabsAdmin.api || {}, { default_selector: 'api.admin' })


GuruLabsAdmin.userNotification = function(usermessage, options) {
	// Convenience function used for displaying on-screen notifications

	// @input options (default={}): JavaScript object of Noty options which
	//	can be used to control the appearance and behavior of a notification
	GuruLabs.userNotification(usermessage, options);
}


GuruLabsAdmin.viewNotifications = function(view) {
	// Convenience function used for connection the notification:user and
	// notification:error signals to the GuruLabsAdmin.userNotification processor.
	// Uses the view's own listenTo method, which will release the resources upon
	// having "view.remove" called.

	// @input view: View which should be connected to the notification signals.
	view.listenTo(view, 'notification:user', GuruLabsAdmin.userNotification);
	view.listenTo(view, 'notification:error', GuruLabsAdmin.userNotification);
}