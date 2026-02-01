// Hardhat deployment script for ImageNFT contract
const hre = require("hardhat");

async function main() {
  const [deployer] = await hre.ethers.getSigners();
  
  console.log("Deploying contracts with the account:", deployer.address);
  console.log("Account balance:", (await hre.ethers.provider.getBalance(deployer.address)).toString());

  const ImageNFT = await hre.ethers.getContractFactory("ImageNFT");
  const imageNFT = await ImageNFT.deploy(deployer.address); // Set deployer as initial owner

  await imageNFT.waitForDeployment();

  const address = await imageNFT.getAddress();
  console.log("ImageNFT deployed to:", address);
  console.log("\nUpdate your .env file with:");
  console.log(`CONTRACT_ADDRESS=${address}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });

