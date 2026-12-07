# Maya-UX-Enhancements
A set of scripts to enhance the user experience in Maya. Keep in mind some of Maya's native scripts are overridden.

`MODULE_PATH` seems to be loading in later than `PYTHON_PATH` and `SCRIPT_PATH`.
Therefore, the scripts in modules are not overriding native files.
And because we want them organized we can still put them in folders,
but we need to add the folder paths directly to `PYTHON_PATH` and `SCRIPT_PATH`


Edit Maya.env to point to where your 09_ux_enhancements directory is.
Ex: `%USERPROFILE%/Documents/maya/2027/prefs/scripts/09_ux_enhancements/`

Then:<br>
`CONFIG_DIR = %USERPROFILE%/Documents/maya/2027/prefs/scripts/`
