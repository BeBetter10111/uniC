unit m; unit s;

int main() {
    double<m> d = 100.0#m;
    double<s> t = 9.58#s;
    double<m> x = d + t;
    return 0;
}
