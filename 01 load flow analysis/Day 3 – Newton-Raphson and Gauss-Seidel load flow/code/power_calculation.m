
clc;
clear;

% Per-unit Y-bus matrix
Ybus = [
    1.28-0.96j,       -1.28+0.96j,        0;
   -1.28+0.96j,        3.413333-2.56j,   -2.133333+1.6j;
    0,                -2.133333+1.6j,    2.133333-1.6j
];

% Initial voltage estimates
V = [
    1.0*exp(1j*0);
    1.0*exp(1j*0);
    1.0*exp(1j*0)
];

% Bus current
I = Ybus * V;

% Complex power injection
S = V .* conj(I);

P = real(S);
Q = imag(S);

disp('Bus Current (p.u.):');
disp(I);

disp('Active Power Injection (p.u.):');
disp(P);

disp('Reactive Power Injection (p.u.):');
disp(Q);
