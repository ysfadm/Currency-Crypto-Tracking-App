"""
Currency-Crypto Tracking Application
A tkinter-based application to track exchange rates and cryptocurrency prices
with real-time updates and price alert functionality.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import requests
import threading
import json
from datetime import datetime
from typing import Dict, List, Optional
import os


class APIManager:
    """Manages API calls for currency and cryptocurrency data."""
    
    EXCHANGE_RATE_API = "https://api.exchangerate-api.com/v4/latest/"
    COINGECKO_API = "https://api.coingecko.com/vs_currencies/markets"
    COINGECKO_BASE = "https://api.coingecko.com/api/v3"
    
    @staticmethod
    def get_exchange_rate(base_currency: str = "USD", target_currency: str = "EUR") -> Optional[float]:
        """
        Fetch exchange rate between two currencies.
        
        Args:
            base_currency: Base currency code (e.g., 'USD')
            target_currency: Target currency code (e.g., 'EUR')
            
        Returns:
            Exchange rate as float, or None if request fails
        """
        try:
            response = requests.get(f"{APIManager.EXCHANGE_RATE_API}{base_currency}")
            response.raise_for_status()
            data = response.json()
            return data['rates'].get(target_currency)
        except requests.RequestException as e:
            print(f"Error fetching exchange rate: {e}")
            return None
    
    @staticmethod
    def get_crypto_price(crypto_id: str = "bitcoin", vs_currency: str = "usd") -> Optional[Dict]:
        """
        Fetch cryptocurrency price from CoinGecko API.
        
        Args:
            crypto_id: Cryptocurrency ID (e.g., 'bitcoin', 'ethereum')
            vs_currency: Target currency (e.g., 'usd', 'eur')
            
        Returns:
            Dictionary with price data, or None if request fails
        """
        try:
            url = f"{APIManager.COINGECKO_BASE}/simple/price"
            params = {
                'ids': crypto_id,
                'vs_currencies': vs_currency,
                'include_market_cap': 'true',
                'include_24hr_vol': 'true',
                'include_24hr_change': 'true'
            }
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get(crypto_id)
        except requests.RequestException as e:
            print(f"Error fetching cryptocurrency price: {e}")
            return None
    
    @staticmethod
    def get_popular_cryptos(vs_currency: str = "usd", limit: int = 10) -> Optional[List[Dict]]:
        """
        Fetch list of popular cryptocurrencies with prices.
        
        Args:
            vs_currency: Target currency
            limit: Number of cryptocurrencies to fetch
            
        Returns:
            List of cryptocurrency data, or None if request fails
        """
        try:
            url = f"{APIManager.COINGECKO_BASE}/coins/markets"
            params = {
                'vs_currency': vs_currency,
                'order': 'market_cap_desc',
                'per_page': limit,
                'page': 1,
                'sparkline': False
            }
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching popular cryptocurrencies: {e}")
            return None


class PriceAlert:
    """Manages price alerts for cryptocurrencies and currencies."""
    
    def __init__(self):
        self.alerts: Dict[str, Dict] = {}
        self.triggered_alerts: set = set()
    
    def add_alert(self, alert_id: str, target_asset: str, alert_type: str, 
                  threshold: float, current_price: float) -> None:
        """
        Add a new price alert.
        
        Args:
            alert_id: Unique identifier for the alert
            target_asset: Asset code (e.g., 'BTC', 'USD/EUR')
            alert_type: 'above' or 'below'
            threshold: Price threshold to trigger alert
            current_price: Current price of the asset
        """
        self.alerts[alert_id] = {
            'asset': target_asset,
            'type': alert_type,
            'threshold': threshold,
            'created_at': datetime.now(),
            'active': True
        }
    
    def remove_alert(self, alert_id: str) -> bool:
        """Remove an alert by ID."""
        if alert_id in self.alerts:
            del self.alerts[alert_id]
            return True
        return False
    
    def check_alerts(self, asset: str, current_price: float) -> List[str]:
        """
        Check if any alerts should be triggered for a given asset.
        
        Args:
            asset: Asset code
            current_price: Current price
            
        Returns:
            List of triggered alert IDs
        """
        triggered = []
        for alert_id, alert_data in self.alerts.items():
            if not alert_data['active'] or alert_data['asset'] != asset:
                continue
            
            # Skip if already triggered to avoid duplicate notifications
            if alert_id in self.triggered_alerts:
                continue
            
            should_trigger = False
            if alert_data['type'] == 'above' and current_price >= alert_data['threshold']:
                should_trigger = True
            elif alert_data['type'] == 'below' and current_price <= alert_data['threshold']:
                should_trigger = True
            
            if should_trigger:
                triggered.append(alert_id)
                self.triggered_alerts.add(alert_id)
        
        return triggered
    
    def reset_triggered(self, alert_id: str) -> None:
        """Reset a triggered alert status."""
        self.triggered_alerts.discard(alert_id)


class CurrencyCryptoTracker:
    """Main application class for tracking currencies and cryptocurrencies."""
    
    # Configuration
    # Popular cryptocurrencies to track (CoinGecko IDs)
    POPULAR_CRYPTOS = [
        'bitcoin',           # BTC
        'ethereum',          # ETH
        'cardano',           # ADA
        'solana',            # SOL
        'ripple',            # XRP
        'polkadot',          # DOT
        'dogecoin',          # DOGE
        'litecoin',          # LTC
        'bitcoin-cash',      # BCH
        'chainlink',         # LINK
        'uniswap',           # UNI
        'polygon',           # MATIC
        'avalanche-2',       # AVAX
        'cosmos',            # ATOM
        'tron',              # TRX
    ]
    
    # Currency pairs to monitor (Base/Target)
    CURRENCY_PAIRS = [
        # USD pairs
        ('USD', 'EUR'),      # US Dollar to Euro
        ('USD', 'GBP'),      # US Dollar to British Pound
        ('USD', 'JPY'),      # US Dollar to Japanese Yen
        ('USD', 'CHF'),      # US Dollar to Swiss Franc
        ('USD', 'CAD'),      # US Dollar to Canadian Dollar
        ('USD', 'AUD'),      # US Dollar to Australian Dollar
        ('USD', 'CNY'),      # US Dollar to Chinese Yuan
        ('USD', 'INR'),      # US Dollar to Indian Rupee
        ('USD', 'MXN'),      # US Dollar to Mexican Peso
        # EUR pairs
        ('EUR', 'GBP'),      # Euro to British Pound
        ('EUR', 'JPY'),      # Euro to Japanese Yen
        ('EUR', 'CHF'),      # Euro to Swiss Franc
        # GBP pairs
        ('GBP', 'JPY'),      # British Pound to Japanese Yen
        # Other pairs
        ('AUD', 'NZD'),      # Australian Dollar to New Zealand Dollar
    ]
    UPDATE_INTERVAL = 30  # seconds
    
    def __init__(self, root: tk.Tk) -> None:
        """Initialize the application."""
        self.root = root
        self.root.title("Currency & Crypto Tracking Application")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Data storage
        self.crypto_prices: Dict = {}
        self.exchange_rates: Dict = {}
        self.api_manager = APIManager()
        self.price_alert = PriceAlert()
        self.stop_update = False
        self.is_updating = False
        
        # Create UI
        self._create_widgets()
        self._start_update_thread()
    
    def _create_widgets(self) -> None:
        """Create the UI components."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="Currency & Cryptocurrency Tracker",
            font=("Arial", 18, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Status label
        self.status_label = ttk.Label(
            main_frame,
            text="Loading data...",
            font=("Arial", 10),
            foreground="blue"
        )
        self.status_label.grid(row=1, column=0, columnspan=3, pady=5)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Create tabs
        self._create_crypto_tab()
        self._create_currency_tab()
        self._create_alerts_tab()
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        refresh_btn = ttk.Button(button_frame, text="Refresh Now", command=self._manual_update)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        exit_btn = ttk.Button(button_frame, text="Exit", command=self._on_exit)
        exit_btn.pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
    
    def _create_crypto_tab(self) -> None:
        """Create cryptocurrency tracking tab."""
        crypto_frame = ttk.Frame(self.notebook)
        self.notebook.add(crypto_frame, text="Cryptocurrencies")
        
        # Create treeview
        columns = ('Cryptocurrency', 'Price (USD)', 'Market Cap', '24h Change', 'Action')
        self.crypto_tree = ttk.Treeview(crypto_frame, columns=columns, height=10)
        self.crypto_tree.column('#0', width=0, stretch=tk.NO)
        self.crypto_tree.column('Cryptocurrency', anchor=tk.W, width=150)
        self.crypto_tree.column('Price (USD)', anchor=tk.CENTER, width=120)
        self.crypto_tree.column('Market Cap', anchor=tk.CENTER, width=150)
        self.crypto_tree.column('24h Change', anchor=tk.CENTER, width=100)
        self.crypto_tree.column('Action', anchor=tk.CENTER, width=100)
        
        self.crypto_tree.heading('#0', text='', anchor=tk.W)
        self.crypto_tree.heading('Cryptocurrency', text='Cryptocurrency', anchor=tk.W)
        self.crypto_tree.heading('Price (USD)', text='Price (USD)', anchor=tk.CENTER)
        self.crypto_tree.heading('Market Cap', text='Market Cap', anchor=tk.CENTER)
        self.crypto_tree.heading('24h Change', text='24h Change', anchor=tk.CENTER)
        self.crypto_tree.heading('Action', text='Action', anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(crypto_frame, orient=tk.VERTICAL, command=self.crypto_tree.yview)
        self.crypto_tree.configure(yscroll=scrollbar.set)
        
        self.crypto_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        crypto_frame.columnconfigure(0, weight=1)
        crypto_frame.rowconfigure(0, weight=1)
    
    def _create_currency_tab(self) -> None:
        """Create currency exchange rate tab."""
        currency_frame = ttk.Frame(self.notebook)
        self.notebook.add(currency_frame, text="Exchange Rates")
        
        columns = ('Currency Pair', 'Rate', 'Reverse Rate')
        self.currency_tree = ttk.Treeview(currency_frame, columns=columns, height=10)
        self.currency_tree.column('#0', width=0, stretch=tk.NO)
        self.currency_tree.column('Currency Pair', anchor=tk.W, width=200)
        self.currency_tree.column('Rate', anchor=tk.CENTER, width=200)
        self.currency_tree.column('Reverse Rate', anchor=tk.CENTER, width=200)
        
        self.currency_tree.heading('#0', text='', anchor=tk.W)
        self.currency_tree.heading('Currency Pair', text='Currency Pair', anchor=tk.W)
        self.currency_tree.heading('Rate', text='Rate', anchor=tk.CENTER)
        self.currency_tree.heading('Reverse Rate', text='Reverse Rate', anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(currency_frame, orient=tk.VERTICAL, command=self.currency_tree.yview)
        self.currency_tree.configure(yscroll=scrollbar.set)
        
        self.currency_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        currency_frame.columnconfigure(0, weight=1)
        currency_frame.rowconfigure(0, weight=1)
    
    def _create_alerts_tab(self) -> None:
        """Create price alerts management tab."""
        alerts_frame = ttk.Frame(self.notebook)
        self.notebook.add(alerts_frame, text="Price Alerts")
        
        # Alert creation frame
        create_frame = ttk.LabelFrame(alerts_frame, text="Create New Alert", padding="10")
        create_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(create_frame, text="Asset:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.alert_asset_var = tk.StringVar(value="bitcoin")
        asset_combo = ttk.Combobox(
            create_frame,
            textvariable=self.alert_asset_var,
            values=self.POPULAR_CRYPTOS,
            state="readonly",
            width=20
        )
        asset_combo.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(create_frame, text="Alert Type:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.alert_type_var = tk.StringVar(value="above")
        type_combo = ttk.Combobox(
            create_frame,
            textvariable=self.alert_type_var,
            values=["above", "below"],
            state="readonly",
            width=10
        )
        type_combo.grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(create_frame, text="Price Threshold (USD):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.alert_threshold_var = tk.DoubleVar(value=50000.0)
        threshold_entry = ttk.Entry(create_frame, textvariable=self.alert_threshold_var, width=15)
        threshold_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        create_alert_btn = ttk.Button(create_frame, text="Create Alert", command=self._create_alert)
        create_alert_btn.grid(row=1, column=2, columnspan=2, padx=5, pady=5)
        
        # Alerts list frame
        list_frame = ttk.LabelFrame(alerts_frame, text="Active Alerts", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ('Asset', 'Type', 'Threshold', 'Status', 'Action')
        self.alerts_tree = ttk.Treeview(list_frame, columns=columns, height=10)
        self.alerts_tree.column('#0', width=0, stretch=tk.NO)
        self.alerts_tree.column('Asset', anchor=tk.W, width=100)
        self.alerts_tree.column('Type', anchor=tk.CENTER, width=80)
        self.alerts_tree.column('Threshold', anchor=tk.CENTER, width=100)
        self.alerts_tree.column('Status', anchor=tk.CENTER, width=80)
        self.alerts_tree.column('Action', anchor=tk.CENTER, width=100)
        
        self.alerts_tree.heading('#0', text='', anchor=tk.W)
        self.alerts_tree.heading('Asset', text='Asset', anchor=tk.W)
        self.alerts_tree.heading('Type', text='Type', anchor=tk.CENTER)
        self.alerts_tree.heading('Threshold', text='Threshold', anchor=tk.CENTER)
        self.alerts_tree.heading('Status', text='Status', anchor=tk.CENTER)
        self.alerts_tree.heading('Action', text='Action', anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.alerts_tree.yview)
        self.alerts_tree.configure(yscroll=scrollbar.set)
        
        self.alerts_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
    
    def _create_alert(self) -> None:
        """Create a new price alert."""
        try:
            asset = self.alert_asset_var.get()
            alert_type = self.alert_type_var.get()
            threshold = self.alert_threshold_var.get()
            
            if threshold <= 0:
                messagebox.showerror("Error", "Threshold must be greater than 0")
                return
            
            alert_id = f"{asset}_{alert_type}_{threshold}_{datetime.now().timestamp()}"
            current_price = self.crypto_prices.get(asset, {}).get('usd', 0)
            
            self.price_alert.add_alert(alert_id, asset, alert_type, threshold, current_price)
            self._update_alerts_display()
            messagebox.showinfo("Success", f"Alert created for {asset}")
        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please check your values.")
    
    def _update_alerts_display(self) -> None:
        """Update the alerts display in the UI."""
        # Clear existing items
        for item in self.alerts_tree.get_children():
            self.alerts_tree.delete(item)
        
        # Add alert items
        for alert_id, alert_data in self.price_alert.alerts.items():
            status = "Triggered" if alert_id in self.price_alert.triggered_alerts else "Active"
            current_price = self.crypto_prices.get(alert_data['asset'], {}).get('usd', 'N/A')
            
            self.alerts_tree.insert(
                '',
                'end',
                iid=alert_id,
                values=(
                    alert_data['asset'].capitalize(),
                    alert_data['type'].capitalize(),
                    f"${alert_data['threshold']:.2f}",
                    status,
                    'Remove'
                )
            )
    
    def _start_update_thread(self) -> None:
        """Start the background update thread."""
        thread = threading.Thread(target=self._update_loop, daemon=True)
        thread.start()
    
    def _update_loop(self) -> None:
        """Background update loop."""
        while not self.stop_update:
            try:
                self._fetch_data()
                self._update_ui()
                
                # Wait for the next update
                for _ in range(self.UPDATE_INTERVAL):
                    if self.stop_update:
                        break
                    threading.Event().wait(1)
            except Exception as e:
                print(f"Error in update loop: {e}")
                threading.Event().wait(5)
    
    def _fetch_data(self) -> None:
        """Fetch data from APIs."""
        self.is_updating = True
        
        # Fetch cryptocurrency prices
        cryptos = self.api_manager.get_popular_cryptos(vs_currency='usd', limit=len(self.POPULAR_CRYPTOS))
        if cryptos:
            for crypto in cryptos:
                crypto_id = crypto['id']
                self.crypto_prices[crypto_id] = {
                    'usd': crypto['current_price'],
                    'market_cap': crypto['market_cap'],
                    'change_24h': crypto['price_change_percentage_24h']
                }
                
                # Check alerts
                triggered = self.price_alert.check_alerts(
                    crypto_id,
                    self.crypto_prices[crypto_id]['usd']
                )
                
                for alert_id in triggered:
                    alert_data = self.price_alert.alerts[alert_id]
                    self.root.after(0, lambda aid=alert_id, a=alert_data, p=self.crypto_prices[crypto_id]['usd']:
                        self._show_alert_notification(aid, a, p))
        
        # Fetch exchange rates
        for base, target in self.CURRENCY_PAIRS:
            rate = self.api_manager.get_exchange_rate(base, target)
            if rate:
                pair_key = f"{base}/{target}"
                self.exchange_rates[pair_key] = rate
        
        self.is_updating = False
    
    def _show_alert_notification(self, alert_id: str, alert_data: Dict, current_price: float) -> None:
        """Show alert notification."""
        asset = alert_data['asset'].upper()
        alert_type = alert_data['type'].upper()
        threshold = alert_data['threshold']
        
        message = (
            f"PRICE ALERT!\n\n"
            f"Asset: {asset}\n"
            f"Current Price: ${current_price:.2f}\n"
            f"Alert Type: {alert_type}\n"
            f"Threshold: ${threshold:.2f}"
        )
        
        messagebox.showwarning("Price Alert Triggered!", message)
        
        # Update status
        self._update_alerts_display()
    
    def _update_ui(self) -> None:
        """Update the UI with fetched data."""
        self.root.after(0, self._update_crypto_display)
        self.root.after(0, self._update_currency_display)
        self.root.after(0, self._update_alerts_display)
        self.root.after(0, self._update_status)
    
    def _update_crypto_display(self) -> None:
        """Update cryptocurrency display."""
        # Clear existing items
        for item in self.crypto_tree.get_children():
            self.crypto_tree.delete(item)
        
        # Add cryptocurrency items
        for crypto_id, prices in self.crypto_prices.items():
            market_cap = prices.get('market_cap', 0)
            market_cap_str = f"${market_cap/1e9:.2f}B" if market_cap else "N/A"
            change = prices.get('change_24h', 0)
            change_str = f"{change:.2f}%" if change else "N/A"
            
            self.crypto_tree.insert(
                '',
                'end',
                values=(
                    crypto_id.capitalize(),
                    f"${prices['usd']:.2f}",
                    market_cap_str,
                    change_str,
                    'Set Alert'
                )
            )
    
    def _update_currency_display(self) -> None:
        """Update currency exchange rate display."""
        # Clear existing items
        for item in self.currency_tree.get_children():
            self.currency_tree.delete(item)
        
        # Add currency items
        for pair, rate in self.exchange_rates.items():
            reverse_rate = 1 / rate if rate else 0
            self.currency_tree.insert(
                '',
                'end',
                values=(
                    pair,
                    f"{rate:.4f}",
                    f"{reverse_rate:.4f}"
                )
            )
    
    def _update_status(self) -> None:
        """Update status label."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status_text = f"Last updated: {timestamp} | Cryptos: {len(self.crypto_prices)} | Rates: {len(self.exchange_rates)}"
        self.status_label.config(text=status_text, foreground="green")
    
    def _manual_update(self) -> None:
        """Trigger manual update."""
        threading.Thread(target=self._fetch_data, daemon=True).start()
    
    def _on_exit(self) -> None:
        """Handle application exit."""
        self.stop_update = True
        self.root.quit()
        self.root.destroy()


def main() -> None:
    """Main entry point of the application."""
    root = tk.Tk()
    app = CurrencyCryptoTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()
