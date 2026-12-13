extends SceneTree
func _initialize():
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
    f.store_line("Godot Engine 4.8")
    f.store_line(Engine.get_license_text())
    for item in Engine.get_copyright_info():
        f.store_line("\n"+item.name)
        for part in item.parts:
            for credit in part.copyright:f.store_line("Copyright "+credit)
            f.store_line("License: "+part.license)
    for code in Engine.get_license_info():
        f.store_line("\n"+str(code))
        f.store_line(Engine.get_license_info()[code])
    f.close()
    quit()
