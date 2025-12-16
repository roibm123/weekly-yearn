import requests
import json

def get_top_yearn_vaults(top_n=10):
    chains = {
        1: 'Ethereum',
        10: 'Optimism',
        137: 'Polygon',
        250: 'Fantom',
        8453: 'Base',
        42161: 'Arbitrum',
        747474: 'Katana'
    }
    
    all_vaults = []
    
    for chain_id, chain_name in chains.items():
        try:
            print(f"Fetching from {chain_name}...")
            response = requests.get(f"https://ydaemon.yearn.fi/{chain_id}/vaults/all", timeout=10)
            if response.status_code != 200:
                print(f"  Skipped (not supported)")
                continue
                
            vaults = response.json()
            v3_count = 0
            
            for v in vaults:
                if not v.get('version', '').startswith('3.'):
                    continue
                
                # Filter based on vault type/kind
                # yearn.fi likely shows "Multi Strategy" vaults but not "Single Strategy"  
                kind = v.get('kind', '')
                vault_type = v.get('type', '')
                
                # Include if it's a yv-prefix vault OR if it's explicitly a "Multi Strategy" type
                symbol = v.get('symbol', '')
                if not (symbol.startswith('yv') or kind == 'Multi Strategy' or vault_type == 'Automated Yearn Vault'):
                    continue
                
                # Exclude single strategy compounders (ys prefix)
                if symbol.startswith('ys'):
                    continue
                
                v3_count += 1
                apr_obj = v.get('apr', {})
                
                # Try ALL possible APY fields and use the highest one
                apy_candidates = []
                
                # Forward APR (estimated future APY)
                forward_apy = apr_obj.get('forwardAPR', {}).get('netAPR')
                if forward_apy and forward_apy > 0:
                    apy_candidates.append(forward_apy)
                
                # Net APR (current APY)
                net_apr = apr_obj.get('netAPR')
                if net_apr and net_apr > 0:
                    apy_candidates.append(net_apr)
                
                # Historical APY (month ago for Ethereum, week ago for others)
                points = apr_obj.get('points', {})
                if chain_id == 1:
                    hist_apy = points.get('monthAgo')
                else:
                    hist_apy = points.get('weekAgo')
                if hist_apy and hist_apy > 0:
                    apy_candidates.append(hist_apy)
                
                # Use the HIGHEST APY found
                if not apy_candidates:
                    continue
                
                best_apy = max(apy_candidates)
                
                all_vaults.append({
                    'name': v.get('name'),
                    'symbol': v.get('symbol'),
                    'chain': chain_name,
                    'apy': best_apy * 100,
                    'tvl': v.get('tvl', {}).get('tvl', 0),
                    'address': v.get('address'),
                    'version': v.get('version')
                })
            
            print(f"  Found {v3_count} V3 vaults")
            
        except Exception as e:
            print(f"  Error: {e}")
            continue
    
    print(f"\nTotal V3 vaults collected: {len(all_vaults)}")
    
    # Sort by APY and get top N
    top_vaults = sorted(all_vaults, key=lambda x: x['apy'], reverse=True)[:top_n]
    
    print(f"\n{'='*90}")
    print(f"Top {top_n} Yearn V3 Vaults by Highest APY (All Chains)")
    print(f"{'='*90}\n")
    
    for i, v in enumerate(top_vaults, 1):
        print(f"{i}. {v['name']} ({v['symbol']})")
        print(f"   Chain: {v['chain']}")
        print(f"   APY: {v['apy']:.2f}%")
        print(f"   TVL: ${v['tvl']:,.2f}")
        print(f"   Version: {v['version']}")
        print(f"   Address: {v['address']}")
        print(f"   {'-'*86}\n")
    
    # Save to file
    with open('top_yearn_vaults.json', 'w') as f:
        json.dump(top_vaults, f, indent=2)
    print("Saved to 'top_yearn_vaults.json'")
    
    return top_vaults

if __name__ == "__main__":
    get_top_yearn_vaults(10)