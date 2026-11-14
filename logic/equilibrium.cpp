// equilibrium.cpp -- the base idea, as code only.
//
// [T]    = restates the original text
// [OPEN] = a point the text leaves undecided; the choice made here is minimal
//
// Build:  g++ -std=c++17 -Wall -o equilibrium equilibrium.cpp
// Run:    ./equilibrium [depth]      (default depth 3)

#include <cstdlib>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

// [T] hard = the register. soft = its division, although it is whole.
//     rem = neither of them -- mathematical.
enum class Kind { Hard, Soft, Rem };

// [T] many possibilities, not all of them necessarily hold.
enum class Truth { Holds, Open };

struct Node {
    Kind kind;
    std::string name;
    Node* whole = nullptr;           // soft -> the register it divides (which stays whole)
    Node* of = nullptr;              // rem  -> what it is the rem of
    std::unique_ptr<Node> s, b;      // reg -> reg(s), reg(b): small and big
    std::unique_ptr<Node> rem;       // rem(this)
};

struct Equation {
    const Node* lhs;
    const Node* rhs;
    Truth truth;
    std::string meaning;
    int depth;
};

// [T] existences that depend on 2 or 3 equations -> counting and order.
struct Existence {
    std::string what;
    std::vector<int> needs;          // indices of the equations it depends on
    int order;
};

class Logic {
public:
    explicit Logic(int max_depth) : max_depth_(max_depth) {
        reg_ = make(Kind::Hard, "reg");
        rem_ = make(Kind::Rem, "rem");
        // [T] if reg = rem there is equilibrium -- but it is also a bug: a collision.
        int collision = equation(reg_.get(), rem_.get(), Truth::Holds,
                                 "equilibrium, and a collision (bug)", 0);
        unfold(reg_.get(), rem_.get(), collision, 0);
    }

    void print() const {
        std::cout << "== structure ==\n";
        print_node(reg_.get(), 0);
        print_node(rem_.get(), 0);

        std::cout << "\n== equations ==\n";
        int holding = 0;
        for (size_t i = 0; i < eqs_.size(); ++i) {
            const Equation& e = eqs_[i];
            if (e.truth == Truth::Holds) ++holding;
            std::cout << "  e" << i << "  [depth " << e.depth << "]  "
                      << e.lhs->name << " = " << e.rhs->name << "   "
                      << (e.truth == Truth::Holds ? "holds" : "open ")
                      << "  -- " << e.meaning << "\n";
        }
        std::cout << "  " << eqs_.size() << " possible, " << holding << " stated to hold\n";

        std::cout << "\n== existences: order, and how many equations each needs ==\n";
        for (size_t k = 2; k <= 3; ++k) {
            std::cout << "  needs " << k << ":\n";
            for (const Existence& x : exs_) {
                if (x.needs.size() != k) continue;
                std::cout << "    #" << x.order << "  " << x.what << "   <- ";
                for (int i : x.needs) std::cout << "e" << i << " ";
                std::cout << "\n";
            }
        }
    }

private:
    void unfold(Node* reg, Node* rem, int collision, int depth) {
        if (depth >= max_depth_) return;

        // [T] so it starts to split: rem stays whole, reg -> reg(s), reg(b).
        reg->s = make(Kind::Soft, reg->name + "(s)", reg);
        reg->b = make(Kind::Soft, reg->name + "(b)", reg);
        Node* s = reg->s.get();
        Node* b = reg->b.get();

        // [T] if rem = reg(b), then reg(s) balances in the middle.
        int balance = equation(rem, b, Truth::Open,
                               "if it holds, " + s->name + " balances in the middle", depth);
        exists(s->name + " balances in the middle", {collision, balance});

        // [T] the rem of reg(b) is reg(s): nesting.
        b->rem = make(Kind::Rem, "rem(" + b->name + ")", nullptr, b);
        int nest = equation(b->rem.get(), s, Truth::Holds, "nesting", depth);
        // [OPEN] which existences exactly depend on 3 equations; nesting is the one used here.
        exists("nesting at depth " + std::to_string(depth + 1), {collision, balance, nest});

        // [T] symmetry and asymmetry: the mirrored relations are possible, not stated.
        equation(rem, s, Truth::Open, "mirror of the balance", depth);
        s->rem = make(Kind::Rem, "rem(" + s->name + ")", nullptr, s);
        equation(s->rem.get(), b, Truth::Open, "mirror of the nesting", depth);

        // [T] and it continues like this.
        // [OPEN] it continues on the stated branch only: rem(reg(b)) = reg(s) has the
        //        same form as reg = rem, so it is the next collision.
        unfold(s, b->rem.get(), nest, depth + 1);
    }

    std::unique_ptr<Node> make(Kind k, std::string name,
                               Node* whole = nullptr, Node* of = nullptr) {
        auto n = std::make_unique<Node>();
        n->kind = k;
        n->name = std::move(name);
        n->whole = whole;
        n->of = of;
        return n;
    }

    int equation(const Node* l, const Node* r, Truth t, std::string meaning, int depth) {
        eqs_.push_back({l, r, t, std::move(meaning), depth});
        return static_cast<int>(eqs_.size()) - 1;
    }

    void exists(std::string what, std::vector<int> needs) {
        exs_.push_back({std::move(what), std::move(needs), static_cast<int>(exs_.size())});
    }

    static const char* kind_name(Kind k) {
        switch (k) {
            case Kind::Hard: return "hard";
            case Kind::Soft: return "soft";
            default:         return "rem, math";
        }
    }

    void print_node(const Node* n, int indent) const {
        std::cout << std::string(indent * 2, ' ') << n->name << "  [" << kind_name(n->kind) << "]";
        if (n->kind == Kind::Soft) std::cout << "  part of " << n->whole->name << ", which stays whole";
        if (n->kind == Kind::Rem && n->of) std::cout << "  of " << n->of->name;
        std::cout << "\n";
        if (n->s) print_node(n->s.get(), indent + 1);
        if (n->b) print_node(n->b.get(), indent + 1);
        if (n->rem) print_node(n->rem.get(), indent + 1);
    }

    int max_depth_;
    std::unique_ptr<Node> reg_, rem_;
    std::vector<Equation> eqs_;
    std::vector<Existence> exs_;
};

int main(int argc, char** argv) {
    int depth = argc > 1 ? std::atoi(argv[1]) : 3;
    Logic logic(depth);
    logic.print();
    return 0;
}
