
clc;
clear;
close all;

%% Base quantities

Sbase = 100;   % MVA
Vbase = 20;    % kV

Zbase = Vbase^2/Sbase;
Ibase = Sbase/(sqrt(3)*Vbase);

%% Line impedances

Z12 = 2 + 1j*1.5;
Z23 = 1.2 + 1j*0.9;

%% Line admittances

y12 = 1/Z12;
y23 = 1/Z23;

%% Construct Y-bus

Ybus = [
    y12,       -y12,        0;
   -y12,  y12+y23,      -y23;
      0,      -y23,       y23
];

%% Per-unit conversion

Ybus_pu = Ybus * Zbase;

%% Display results

disp('Y-BUS MATRIX IN SIEMENS');
disp(Ybus);

disp('Y-BUS MATRIX IN PER UNIT');
disp(Ybus_pu);

fprintf('Base impedance = %.4f ohms\n',Zbase);
fprintf('Base current = %.4f kA\n',Ibase);

%% Export results to text file

fileID = fopen('results/ybus_results.txt','w');

fprintf(fileID,'Y-BUS MATRIX IN SIEMENS\n');

for i = 1:3
    for j = 1:3
        fprintf(fileID,'%.6f%+.6fj\t',...
            real(Ybus(i,j)),imag(Ybus(i,j)));
    end
    fprintf(fileID,'\n');
end

fprintf(fileID,'\nY-BUS MATRIX IN PER UNIT\n');

for i = 1:3
    for j = 1:3
        fprintf(fileID,'%.6f%+.6fj\t',...
            real(Ybus_pu(i,j)),imag(Ybus_pu(i,j)));
    end
    fprintf(fileID,'\n');
end

fclose(fileID);

disp('Y-bus results exported successfully.');
