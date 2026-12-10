@tool
extends EditorPlugin


func _enable_plugin() -> void:
	add_autoload_singleton("PixelFx", "res://addons/pixel_fx/pixel_fx.gd")


func _disable_plugin() -> void:
	remove_autoload_singleton("PixelFx")
