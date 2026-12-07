# Maya-UX-Enhancements
A set of scripts to enhance the user experience in Maya. Keep in mind some of Maya's native scripts are overriden.

Because <b>MODULE_PATH</b> seems to be loading in later than <b>PYTHON_PATH</b> and <b>SCRIPT_PATH</b>
scripts in modules are not overriding native files. Beause we want them organized we can still put them in folders
but we need to add the folder paths directly to <b>PYTHON_PATH</b> and <b>SCRIPT_PATH</b>


Edit Maya.env to point to where your 09_ux_enhancements directory is.
Ex: <b>%USERPROFILE%/Documents/maya/2027/prefs/scripts/09_ux_enhancements/</b>

Then:<br>
<b>CONFIG_DIR = %USERPROFILE%/Documents/maya/2027/prefs/scripts/</b>
