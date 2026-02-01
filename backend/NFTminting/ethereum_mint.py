import os
import json
from web3 import Web3
from eth_account import Account
from dotenv import load_dotenv
import requests
import base64
from typing import Optional, Tuple

load_dotenv()

# Configuration
RPC_URL = os.getenv("ETHEREUM_RPC_URL", "https://sepolia.infura.io/v3/YOUR_INFURA_KEY")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")  # Deployer/minter private key
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")  # Deployed contract address
CHAIN_ID = int(os.getenv("CHAIN_ID", "11155111"))  # Sepolia testnet default

# ABI for the ImageNFT contract
CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "address", "name": "to", "type": "address"},
            {"internalType": "string", "name": "name", "type": "string"},
            {"internalType": "string", "name": "description", "type": "string"},
            {"internalType": "string", "name": "imageURI", "type": "string"},
            {"internalType": "string", "name": "externalURL", "type": "string"}
        ],
        "name": "mintNFT",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "totalSupply",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "tokenId", "type": "uint256"}],
        "name": "tokenURI",
        "outputs": [{"internalType": "string", "name": "", "type": "string"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "tokenId", "type": "uint256"}],
        "name": "getTokenMetadata",
        "outputs": [
            {"internalType": "string", "name": "name", "type": "string"},
            {"internalType": "string", "name": "description", "type": "string"},
            {"internalType": "string", "name": "imageURI", "type": "string"},
            {"internalType": "string", "name": "externalURL", "type": "string"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]


def upload_to_ipfs(image_path: str) -> Optional[str]:
    """
    Upload image to IPFS using Pinata or similar service.
    Returns IPFS hash/URL or None if upload fails.
    """
    PINATA_API_KEY = os.getenv("PINATA_API_KEY")
    PINATA_SECRET_KEY = os.getenv("PINATA_SECRET_KEY")
    
    if not PINATA_API_KEY or not PINATA_SECRET_KEY:
        print("⚠️  Pinata credentials not found. Using local file path.")
        return f"file://{os.path.abspath(image_path)}"
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': f}
            headers = {
                'pinata_api_key': PINATA_API_KEY,
                'pinata_secret_api_key': PINATA_SECRET_KEY
            }
            response = requests.post(
                'https://api.pinata.cloud/pinning/pinFileToIPFS',
                files=files,
                headers=headers
            )
            if response.status_code == 200:
                ipfs_hash = response.json()['IpfsHash']
                return f"https://gateway.pinata.cloud/ipfs/{ipfs_hash}"
    except Exception as e:
        print(f"⚠️  IPFS upload failed: {e}")
    
    return f"file://{os.path.abspath(image_path)}"


def mint_nft(
    recipient_address: str,
    name: str,
    description: str,
    image_path: str,
    external_url: str = ""
) -> Tuple[Optional[int], Optional[str], Optional[str]]:
    """
    Mint an NFT on Ethereum.
    
    Returns:
        (token_id, transaction_hash, error_message)
    """
    if not PRIVATE_KEY:
        return None, None, "PRIVATE_KEY not set in environment"
    
    if not CONTRACT_ADDRESS:
        return None, None, "CONTRACT_ADDRESS not set in environment"
    
    try:
        # Initialize Web3
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        if not w3.is_connected():
            return None, None, f"Failed to connect to RPC: {RPC_URL}"
        
        # Get account
        account = Account.from_key(PRIVATE_KEY)
        
        # Upload image to IPFS or use local path
        image_uri = upload_to_ipfs(image_path)
        
        # Get contract
        contract = w3.eth.contract(address=Web3.to_checksum_address(CONTRACT_ADDRESS), abi=CONTRACT_ABI)
        
        # Build transaction
        mint_function = contract.functions.mintNFT(
            Web3.to_checksum_address(recipient_address),
            name,
            description,
            image_uri,
            external_url
        )
        
        # Estimate gas
        gas_estimate = mint_function.estimate_gas({'from': account.address})
        
        # Build transaction
        transaction = mint_function.build_transaction({
            'from': account.address,
            'nonce': w3.eth.get_transaction_count(account.address),
            'gas': int(gas_estimate * 1.2),  # Add 20% buffer
            'gasPrice': w3.eth.gas_price,
            'chainId': CHAIN_ID
        })
        
        # Sign transaction
        signed_txn = account.sign_transaction(transaction)
        
        # Send transaction
        tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        # Wait for receipt
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
        
        if receipt.status == 1:
            # Get token ID from event or totalSupply
            token_id = contract.functions.totalSupply().call() - 1
            tx_hash_hex = receipt.transactionHash.hex()
            
            print(f"✅ NFT minted successfully!")
            print(f"   Token ID: {token_id}")
            print(f"   Transaction Hash: {tx_hash_hex}")
            print(f"   Recipient: {recipient_address}")
            print(f"   Image URI: {image_uri}")
            
            return token_id, tx_hash_hex, None
        else:
            return None, None, "Transaction failed"
            
    except Exception as e:
        error_msg = f"Minting failed: {str(e)}"
        print(f"❌ {error_msg}")
        return None, None, error_msg


def mint_image(
    image_path: str,
    recipient_address: str = None,
    name: str = None,
    description: str = None
) -> Tuple[Optional[str], Optional[int], Optional[str]]:
    """
    Mint NFT from image file.
    Compatible with the old mint.py interface.
    
    Returns:
        (log_file_path, token_id, transaction_output)
    """
    if not recipient_address:
        # Use deployer address as recipient if not provided
        if PRIVATE_KEY:
            account = Account.from_key(PRIVATE_KEY)
            recipient_address = account.address
        else:
            return None, None, "No recipient address provided and no PRIVATE_KEY set"
    
    if not name:
        filename = os.path.basename(image_path)
        name = f"My NFT ({filename})"
    
    if not description:
        filename = os.path.basename(image_path)
        description = f"Minted from local file: {filename}"
    
    token_id, tx_hash, error = mint_nft(
        recipient_address,
        name,
        description,
        image_path,
        "https://example.com"
    )
    
    if error:
        return None, None, error
    
    # Create log file
    output_dir = os.path.join(os.path.dirname(__file__), "output_information")
    os.makedirs(output_dir, exist_ok=True)
    
    log_content = f"""NFT Minted Successfully
====================
Token ID: {token_id}
Transaction Hash: {tx_hash}
Recipient: {recipient_address}
Name: {name}
Description: {description}
Image Path: {image_path}
Blockchain: Ethereum
Network: {'Sepolia Testnet' if CHAIN_ID == 11155111 else f'Chain ID {CHAIN_ID}'}
"""
    
    log_file_path = os.path.join(output_dir, f"{token_id}.txt")
    with open(log_file_path, "w", encoding="utf-8") as f:
        f.write(log_content)
    
    return log_file_path, token_id, log_content


def mint_latest():
    """
    Mint NFT for the latest image in the configured directory.
    Compatible with the old mint.py interface.
    """
    NFT_IMAGES_DIR = os.getenv("NFT_IMAGES_DIR", "C:/Users/Atharav Jadhav/Downloads")
    
    if not os.path.exists(NFT_IMAGES_DIR):
        print(f"❌ Images directory {NFT_IMAGES_DIR} not found")
        return
    
    # Get all files in NFT_IMAGES_DIR
    files = [
        os.path.join(NFT_IMAGES_DIR, f)
        for f in os.listdir(NFT_IMAGES_DIR)
        if os.path.isfile(os.path.join(NFT_IMAGES_DIR, f))
    ]
    
    if not files:
        print("❌ No images found in the folder.")
        return
    
    # Pick latest file by modification time
    latest_file = max(files, key=os.path.getmtime)
    filename = os.path.basename(latest_file)
    
    # Metadata
    name = f"My NFT ({filename})"
    description = f"Minted from local file: {filename}"
    
    # Mint
    log_file, token_id, output = mint_image(latest_file, name=name, description=description)
    
    if token_id:
        print(f"✅ NFT minted! Token ID: {token_id}")
    else:
        print(f"❌ Minting failed: {output}")


if __name__ == "__main__":
    mint_latest()

