// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// Install OpenZeppelin: npm install @openzeppelin/contracts
import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Counters.sol";

contract ImageNFT is ERC721, ERC721URIStorage, Ownable {
    using Counters for Counters.Counter;
    
    Counters.Counter private _tokenIdCounter;
    
    // Mapping from token ID to metadata
    mapping(uint256 => string) private _tokenNames;
    mapping(uint256 => string) private _tokenDescriptions;
    mapping(uint256 => string) private _tokenExternalURLs;
    
    event NFTMinted(
        uint256 indexed tokenId,
        address indexed to,
        string name,
        string imageURI
    );
    
    constructor(address initialOwner) ERC721("ImageNFT", "INFT") Ownable(initialOwner) {}
    
    function mintNFT(
        address to,
        string memory name,
        string memory description,
        string memory imageURI,
        string memory externalURL
    ) public onlyOwner returns (uint256) {
        uint256 tokenId = _tokenIdCounter.current();
        _tokenIdCounter.increment();
        
        _safeMint(to, tokenId);
        _setTokenURI(tokenId, imageURI);
        
        _tokenNames[tokenId] = name;
        _tokenDescriptions[tokenId] = description;
        _tokenExternalURLs[tokenId] = externalURL;
        
        emit NFTMinted(tokenId, to, name, imageURI);
        
        return tokenId;
    }
    
    function getTokenMetadata(uint256 tokenId) public view returns (
        string memory name,
        string memory description,
        string memory imageURI,
        string memory externalURL
    ) {
        require(_ownerOf(tokenId) != address(0), "Token does not exist");
        return (
            _tokenNames[tokenId],
            _tokenDescriptions[tokenId],
            tokenURI(tokenId),
            _tokenExternalURLs[tokenId]
        );
    }
    
    function totalSupply() public view returns (uint256) {
        return _tokenIdCounter.current();
    }
    
    // Override required by Solidity
    function tokenURI(uint256 tokenId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (string memory)
    {
        return super.tokenURI(tokenId);
    }
    
    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}

