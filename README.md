---

# NFT Brand Customizer

**NFT Brand Customizer** is a full-stack NFT dashboard application that allows users to:

* Connect Ethereum wallets (Coinbase Wallet, MetaMask)
* View and manage multiple NFT collections
* Mint custom branded NFTs on Ethereum
* Fetch floor prices using **OpenSea MCP**
* Explore NFT metadata and details across Ethereum

The application is built with **Python backend**, **React/Next.js frontend**, and integrates with Ethereum blockchain.

---

## Features

* **Wallet Integration**: Securely connect Ethereum wallets (Coinbase Wallet, MetaMask).
* **NFT Collection Viewer**: Browse NFTs from multiple collections.
* **NFT Minting**: Mint custom branded NFTs directly on Ethereum blockchain.
* **OpenSea MCP Integration**: Fetch live floor prices for NFT collections.
* **Ethereum Blockchain Support**: Full Ethereum integration with ERC-721 standard.
* **Real-time Updates**: Dynamic updates for NFT balances and floor prices.

---

## Tech Stack

**Frontend:**

* React + Next.js
* TypeScript
* Tailwind CSS
* Coinbase Wallet SDK
* Ethers.js

**Backend:**

* Python 3.x
* FastAPI
* Web3.py (Ethereum integration)
* FastMCP (for OpenSea MCP)
* Requests, dotenv

**Blockchain & Wallet:**

* Ethereum (ERC-721 NFT standard)
* Coinbase Wallet SDK
* Web3.py for backend blockchain interactions

---

## Prerequisites

* Python 3.10+
* Node.js 18+ (for frontend)
* npm or yarn
* OpenSea MCP API key
* Ethereum wallet (Coinbase Wallet or MetaMask)
* Ethereum RPC endpoint (Infura, Alchemy, or public RPC)
* Private key for minting (keep secure!)
* Optional: Pinata API keys for IPFS storage

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/nft-brand-customizer.git
cd nft-brand-customizer
```

---

### 2. Backend Setup

```bash
cd backend
python -m venv venv
# Activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

Create a `.env` file in `backend/`:

```env
# OpenSea API
OPENSEA_MCP_KEY=your_opensea_mcp_key_here
OPENSEA_API_KEY=your_opensea_api_key_here

# Ethereum Configuration
ETHEREUM_RPC_URL=https://sepolia.infura.io/v3/YOUR_INFURA_KEY
# OR use Alchemy: https://eth-sepolia.g.alchemy.com/v2/YOUR_ALCHEMY_KEY
# OR use public RPC: https://rpc.sepolia.org

# Contract Address (after deploying the smart contract)
CONTRACT_ADDRESS=0x...

# Private Key (for minting - KEEP SECURE!)
PRIVATE_KEY=your_private_key_here

# Chain ID (11155111 for Sepolia, 1 for Mainnet, 5 for Goerli)
CHAIN_ID=11155111

# Optional: IPFS Storage (Pinata)
PINATA_API_KEY=your_pinata_api_key
PINATA_SECRET_KEY=your_pinata_secret_key

# Optional: NFT Images Directory
NFT_IMAGES_DIR=C:/Users/Atharav Jadhav/Downloads
```

---

### 3. Deploy Smart Contract

Before minting, you need to deploy the ERC-721 contract:

1. Install Hardhat or use Remix IDE
2. Compile `backend/NFTminting/contracts/ImageNFT.sol`
3. Deploy to your target network (Sepolia testnet recommended for testing)
4. Update `CONTRACT_ADDRESS` in `.env`

**Quick Deploy with Hardhat:**

```bash
cd backend/NFTminting/contracts
npm install --save-dev hardhat @nomicfoundation/hardhat-toolbox
npx hardhat compile
npx hardhat run scripts/deploy.js --network sepolia
```

---

### 4. Start Backend Services

**Terminal 1:** Main API Server
```bash
cd backend/
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2:** OpenSea MCP Server (optional)
```bash
cd backend/mcp
python server.py
```

**Terminal 3:** Wallet Balance Service (optional)
```bash
cd backend/
uvicorn getBalances:app --reload --host 0.0.0.0 --port 8001
```

---

### 5. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

* Open browser at `http://localhost:3000`
* Connect your Ethereum wallet to view NFT collections and mint NFTs

---

## Smart Contract

The project uses an ERC-721 compliant smart contract (`ImageNFT.sol`) that supports:

* Standard NFT minting with metadata
* Token URI storage
* Custom metadata (name, description, image URI, external URL)
* Owner-only minting (controlled by backend)

---

## API Endpoints

### Mint NFT
```
POST /api/mint-nft
Content-Type: multipart/form-data

Parameters:
- file: Image file (PNG, JPG, etc.)
- brand: Brand name for the NFT
- recipient_address: Ethereum address to receive the NFT (optional, defaults to deployer)
```

### Edit NFT
```
POST /api/edit-nft
Content-Type: multipart/form-data

Parameters:
- file_url: URL of the NFT image
- brand: Brand name to apply
- metadata_url: Optional metadata URL
```

### Get User NFTs
```
GET /nfts/{username}
Returns: User's NFT collection from OpenSea
```

### Get Collection NFTs
```
GET /collection/{collectionName}
Returns: NFTs from a specific collection
```

---

## Dependencies

**Python Backend:**

```bash
pip install -r requirements.txt
```

Key packages:
- `web3` - Ethereum blockchain interaction
- `eth-account` - Ethereum account management
- `fastapi` - API framework
- `fastmcp` - OpenSea MCP integration

**Frontend:**

```bash
npm install
```

Key packages:
- `@coinbase/wallet-sdk` - Wallet connection
- `ethers` - Ethereum library
- `next` - React framework
- `react` - UI library

---

## Security Notes

⚠️ **IMPORTANT:**

1. **Never commit your private key** to version control
2. Use environment variables for all sensitive data
3. For production, use a hardware wallet or secure key management service
4. Test on testnets (Sepolia) before mainnet deployment
5. Review gas costs before minting on mainnet

---

## Troubleshooting

### Minting Fails
- Check that `CONTRACT_ADDRESS` is set correctly
- Verify `PRIVATE_KEY` has sufficient ETH for gas
- Ensure RPC URL is correct and accessible
- Check contract is deployed and minter role is set

### Wallet Connection Issues
- Ensure MetaMask or Coinbase Wallet is installed
- Check network matches your backend configuration (Sepolia/Mainnet)
- Clear browser cache and try again

### IPFS Upload Fails
- Verify Pinata credentials if using IPFS
- System will fall back to local file paths if IPFS unavailable

---

## License

MIT License

---
