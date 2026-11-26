function vehicle = load(filename)
%LOAD Load a vehicle definition from a JSON file.
%   VEHICLE = LOAD(FILENAME) reads the JSON file at FILENAME and returns a
%   MATLAB struct representing the vehicle data. JSON null values are
%   converted to MATLAB NaN according to the vehkit schema. Syntax or
%   structural errors in the JSON text produce
%   vehkit:invalidJSONStructure.
%
%   See also vehkit.save, vehkit.validate.

arguments
    filename {mustBeTextScalar}
end

filename = string(filename);
text = fileread(filename);
try
    vehicle = jsondecode(text);
catch cause
    baseException = MException( ...
        "vehkit:invalidJSONStructure", ...
        "Invalid JSON in file %s: %s", filename, cause.message);
    baseException = addCause(baseException, cause);
    throw(baseException);
end
firstText = strip(erase(string(text), char(65279)));
if ~startsWith(firstText, "{")
    throw(MException('vehkit:invalidJSONStructure', ...
        'JSON root must be an object'));
end
if isfield(vehicle, 'geometry') && isfield(vehicle.geometry, 'x_is_derived')
    throw(MException('vehkit:invalidJSONStructure', ...
        'Unrecognized field: geometry.x_is_derived'));
end

if isfield(vehicle, 'tyre')
    tyreRaw = vehicle.tyre;
    vehicle = rmfield(vehicle, 'tyre');
    vehicle = vehkit.internal.replaceEmptyWithNaN(vehicle);
    vehicle.tyre = tyreRaw;
else
    vehicle = vehkit.internal.replaceEmptyWithNaN(vehicle);
end