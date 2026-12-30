unit m; unit s; unit kg;
unit N = kg*m/s^2;

extern int log_open();
extern void log_close(int handle);

double<N> force(double<kg> mass, double<m/s^2> a) {
    return mass * a;
}

int main() {
    int log = log_open();
    defer log_close(log);

    double<m> d = 100.0#m;
    double<s> t = 9.58#s;
    double<m/s> v = d / t;

    v |> print();
    70.0#kg |> force(9.8#(m/s^2)) |> print();
    return 0;
}
