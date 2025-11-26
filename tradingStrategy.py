# Compare two trading strategies over 10 years starting with 10,000
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

initial_capital = 10_000
years = 10
tax_rate = 0.50

# Parameters
annual_return_1 = 0.10
annual_return_2 = 0.15

# Strategy 1:
# Annual pre-tax return 10%; never sell until the end of year 10.
# On year 10, sell everything and pay 50% tax on the total capital gain.
def strategy_1_ending_capital(initial, annual_return, years, tax_rate):
    # Grow without tax for all years
    pre_tax_final = initial * (1 + annual_return) ** years
    
    # Capital gain is final value minus initial cost basis
    gain = pre_tax_final - initial
    
    # Pay tax only on the gain at the end
    tax = gain * tax_rate
    after_tax_final = pre_tax_final - tax
    
    return after_tax_final, pre_tax_final, gain, tax

# Strategy 2:
# Annual pre-tax return 20%; realize the gain every year and pay 50% tax.
# Then reinvest the after-tax proceeds; no tax at the end (already paid each year).
def strategy_2_ending_capital(initial, annual_return, years, tax_rate):
    capital = initial

    for year in range(1, years + 1):
        gain = capital * annual_return
        tax = gain * tax_rate
        capital = capital + gain - tax  # reinvest after-tax profit

    return capital

# Strategy 1 with yearly tracking (pre-tax values)
def strategy_1_yearly_values(initial, annual_return, years):
    yearly_pretax = [initial]

    for year in range(1, years + 1):
        pre_tax_value = initial * (1 + annual_return) ** year
        yearly_pretax.append(pre_tax_value)

    return yearly_pretax

# Strategy 2 with yearly tracking (after-tax values)
def strategy_2_yearly_values(initial, annual_return, years, tax_rate):
    yearly_aftertax = [initial]
    capital = initial

    for year in range(1, years + 1):
        gain = capital * annual_return
        tax = gain * tax_rate
        capital = capital + gain - tax
        yearly_aftertax.append(capital)

    return yearly_aftertax



# Compute results
s1_after_tax, s1_pre_tax, s1_gain, s1_tax = strategy_1_ending_capital(
    initial_capital, annual_return_1, years, tax_rate
)
s2_after_tax = strategy_2_ending_capital(
    initial_capital, annual_return_2, years, tax_rate
)

# Print comparison
print(f"=== Strategy 1: {annual_return_1*100:.0f}%/year, tax only at the end (50% on gain) ===")
print(f"Pre-tax final value:         ${s1_pre_tax:,.2f}")
print(f"Total gain before tax:       ${s1_gain:,.2f}")
print(f"Tax paid at the end (50%):   ${s1_tax:,.2f}")
print(f"After-tax final capital:     ${s1_after_tax:,.2f}")
print()

print(f"=== Strategy 2: {annual_return_2*100:.0f}%/year, gains realized and taxed yearly (50%) ===")
print(f"After-tax final capital:     ${s2_after_tax:,.2f}")
print()

print("=== Comparison ===")
print(f"Strategy 1 after-tax:        ${s1_after_tax:,.2f}")
print(f"Strategy 2 after-tax:        ${s2_after_tax:,.2f}")
print(f"Difference (2 - 1):          ${s2_after_tax - s1_after_tax:,.2f}")

# Get yearly values for plotting
s1_yearly_pretax = strategy_1_yearly_values(initial_capital, annual_return_1, years)
s2_yearly_aftertax = strategy_2_yearly_values(initial_capital, annual_return_2, years, tax_rate)

# Create plot
plt.figure(figsize=(10, 6))
year_labels = list(range(0, years + 1))

plt.plot(year_labels, s1_yearly_pretax, marker='o', label=f'Strategy 1 (Pre-tax, {annual_return_1*100:.0f}%)', linewidth=2.5, markersize=6)
plt.plot(year_labels, s2_yearly_aftertax, marker='s', label=f'Strategy 2 (After-tax, {annual_return_2*100:.0f}%)', linewidth=2.5, markersize=6)

# Add Strategy 1 after-tax value at year 10
plt.plot(years, s1_after_tax, marker='D', color='red', markersize=10,
         label='Strategy 1 (After-tax at Year 10)', zorder=5)

# Draw a line showing the tax impact at year 10
plt.plot([years, years], [s1_after_tax, s1_pre_tax], 'r--', linewidth=2, alpha=0.6, label='Tax Impact')

plt.xlabel('Year', fontsize=12, fontweight='bold')
plt.ylabel('Capital ($)', fontsize=12, fontweight='bold')
plt.title('Yearly Capital Comparison: Strategy 1 (Pre-tax) vs Strategy 2 (After-tax)', fontsize=14, fontweight='bold', pad=20)
plt.legend(fontsize=11, frameon=True, shadow=True)
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.show()