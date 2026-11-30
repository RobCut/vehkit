function export_reference()
%EXPORT_REFERENCE Save MATLAB reference results for the Python port.
%   Reads every JSON in data/ and tests/fixtures/, records the outcome of
%   load + validate and of each computation, and writes everything to
%   tests/reference/. The canonical output of vehkit.save is stored in
%   tests/reference/saved/.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(fullfile(root, 'src'));
outDir = fullfile(root, 'tests', 'reference');
savedDir = fullfile(outDir, 'saved');
if ~isfolder(savedDir)
    mkdir(savedDir);
end

cases = {};
for folder = ["data", "tests/fixtures"]
    files = dir(fullfile(root, folder, '*.json'));
    for f = 1:numel(files)
        c = struct();
        c.input = char(folder + "/" + files(f).name);
        try
            vehicle = vehkit.validate(vehkit.load( ...
                fullfile(files(f).folder, files(f).name)));
            c.status = 'ok';
        catch err
            c.status = err.identifier;
            cases{end+1} = c; %#ok<AGROW>
            continue
        end
        c.wheelbase = capture(@() vehkit.geometry.wheelbase(vehicle));
        c.cg_to_axles = capture(@() toList(vehkit.geometry.cgToAxles(vehicle)));
        c.track_widths = capture(@() toList(vehkit.geometry.trackWidths(vehicle)));
        c.wheel_centres = capture(@() toRows(vehkit.geometry.wheelCentres(vehicle)));
        c.wheel_centres_strict = capture( ...
            @() toRows(vehkit.geometry.wheelCentresStrict(vehicle)));
        c.static_axle_loads = capture(@() toList(vehkit.staticLoads.axles(vehicle)));
        vehkit.save(vehicle, fullfile(savedDir, files(f).name));
        cases{end+1} = c; %#ok<AGROW>
    end
end

reference = struct();
reference.matlab_release = version('-release');
reference.vehkit_version = vehkit.version();
reference.cases = cases;
outFile = fullfile(outDir, 'matlab_reference.json');
writelines(jsonencode(reference, 'PrettyPrint', true), outFile);

for k = 1:numel(cases)
    fprintf('%-45s %s\n', cases{k}.input, cases{k}.status);
end
fprintf('Written: %s\n', outFile);
end

function r = capture(fn)
%capture Return the value of FN, or the identifier of the error it raises.
r = struct();
try
    r.value = fn();
    r.status = 'ok';
catch err
    r.status = err.identifier;
end
end

function c = toList(v)
%toList Force a JSON array, also for a single element.
c = num2cell(v(:));
end

function c = toRows(m)
%toRows Force a JSON array of rows, also for a single row.
c = cell(size(m, 1), 1);
for i = 1:size(m, 1)
    c{i} = m(i, :);
end
end
