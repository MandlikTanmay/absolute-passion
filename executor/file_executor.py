import os
import shutil
import zipfile
import logging
from typing import Dict, Any, Tuple, List
from pathlib import Path
from .base_executor import BaseExecutor
from config.settings import MAX_FILE_SIZE, ALLOWED_FILE_EXTENSIONS, FORBIDDEN_PATHS

logger = logging.getLogger(__name__)

class FileExecutor(BaseExecutor):
    """Executor for file system operations"""
    
    def execute(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute file operation intent"""
        operation = intent_data.get("operation")
        
        try:
            if operation == "create":
                return self._create_file(intent_data)
            elif operation == "delete":
                return self._delete_file(intent_data)
            elif operation == "move":
                return self._move_file(intent_data)
            elif operation == "copy":
                return self._copy_file(intent_data)
            elif operation == "rename":
                return self._rename_file(intent_data)
            elif operation == "compress":
                return self._compress_files(intent_data)
            elif operation == "extract":
                return self._extract_archive(intent_data)
            elif operation == "read":
                return self._read_file(intent_data)
            elif operation == "organize":
                return self._organize_files(intent_data)
            elif intent_data.get("intent") == "search_operation":
                return self._search_operation(intent_data)
            else:
                return False, f"Unsupported file operation: {operation}"
        
        except Exception as e:
            logger.error(f"File executor error: {e}")
            return False, f"File operation failed: {str(e)}"
        
        finally:
            self.log_action(intent_data, True, f"File operation {operation} completed")
    
    def _validate_path(self, path: str) -> Tuple[bool, str]:
        """Validate file path for safety"""
        path_obj = Path(path).resolve()
        
        # Check forbidden paths
        for forbidden in FORBIDDEN_PATHS:
            if str(path_obj).startswith(forbidden):
                return False, f"Access denied to protected path: {forbidden}"
        
        return True, "Path validated"
    
    def _create_file(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Create a new file or directory"""
        source_path = intent_data.get("source_path")
        content = intent_data.get("content", "")
        is_directory = intent_data.get("is_directory", False)
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would create {source_path}"
        
        valid, msg = self._validate_path(source_path)
        if not valid:
            return False, msg
        
        try:
            path = Path(source_path)
            
            if is_directory:
                path.mkdir(parents=True, exist_ok=True)
                return True, f"Directory created: {source_path}"
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding='utf-8')
                return True, f"File created: {source_path}"
        
        except Exception as e:
            return False, f"Failed to create: {str(e)}"
    
    def _delete_file(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Delete a file or directory"""
        source_path = intent_data.get("source_path")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would delete {source_path}"
        
        valid, msg = self._validate_path(source_path)
        if not valid:
            return False, msg
        
        try:
            path = Path(source_path)
            
            if not path.exists():
                return False, f"Path does not exist: {source_path}"
            
            if path.is_dir():
                shutil.rmtree(path)
                return True, f"Directory deleted: {source_path}"
            else:
                path.unlink()
                return True, f"File deleted: {source_path}"
        
        except Exception as e:
            return False, f"Failed to delete: {str(e)}"
    
    def _move_file(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Move a file or directory"""
        source_path = intent_data.get("source_path")
        destination_path = intent_data.get("destination_path")
        
        if not destination_path:
            return False, "Destination path required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would move {source_path} to {destination_path}"
        
        valid, msg = self._validate_path(source_path)
        if not valid:
            return False, msg
        
        valid, msg = self._validate_path(destination_path)
        if not valid:
            return False, msg
        
        try:
            shutil.move(source_path, destination_path)
            return True, f"Moved {source_path} to {destination_path}"
        
        except Exception as e:
            return False, f"Failed to move: {str(e)}"
    
    def _copy_file(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Copy a file or directory"""
        source_path = intent_data.get("source_path")
        destination_path = intent_data.get("destination_path")
        
        if not destination_path:
            return False, "Destination path required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would copy {source_path} to {destination_path}"
        
        valid, msg = self._validate_path(source_path)
        if not valid:
            return False, msg
        
        try:
            path = Path(source_path)
            
            if path.is_dir():
                shutil.copytree(source_path, destination_path)
            else:
                shutil.copy2(source_path, destination_path)
            
            return True, f"Copied {source_path} to {destination_path}"
        
        except Exception as e:
            return False, f"Failed to copy: {str(e)}"
    
    def _rename_file(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Rename a file or directory"""
        source_path = intent_data.get("source_path")
        destination_path = intent_data.get("destination_path")
        
        if not destination_path:
            return False, "New name required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would rename {source_path} to {destination_path}"
        
        try:
            Path(source_path).rename(destination_path)
            return True, f"Renamed {source_path} to {destination_path}"
        
        except Exception as e:
            return False, f"Failed to rename: {str(e)}"
    
    def _compress_files(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Compress files into a ZIP archive"""
        source_path = intent_data.get("source_path")
        destination_path = intent_data.get("destination_path")
        
        if not destination_path:
            destination_path = source_path + ".zip"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would compress {source_path} to {destination_path}"
        
        try:
            with zipfile.ZipFile(destination_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                path = Path(source_path)
                
                if path.is_file():
                    zipf.write(path, path.name)
                elif path.is_dir():
                    for file in path.rglob('*'):
                        if file.is_file():
                            zipf.write(file, file.relative_to(path.parent))
            
            return True, f"Compressed to {destination_path}"
        
        except Exception as e:
            return False, f"Failed to compress: {str(e)}"
    
    def _extract_archive(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Extract a ZIP archive"""
        source_path = intent_data.get("source_path")
        destination_path = intent_data.get("destination_path")
        
        if not destination_path:
            destination_path = Path(source_path).parent
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would extract {source_path} to {destination_path}"
        
        try:
            with zipfile.ZipFile(source_path, 'r') as zipf:
                zipf.extractall(destination_path)
            
            return True, f"Extracted to {destination_path}"
        
        except Exception as e:
            return False, f"Failed to extract: {str(e)}"
    
    def _read_file(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Read file contents"""
        source_path = intent_data.get("source_path")
        
        valid, msg = self._validate_path(source_path)
        if not valid:
            return False, msg
        
        try:
            path = Path(source_path)
            
            if not path.exists():
                return False, f"File does not exist: {source_path}"
            
            if path.stat().st_size > MAX_FILE_SIZE:
                return False, f"File too large (max {MAX_FILE_SIZE} bytes)"
            
            content = path.read_text(encoding='utf-8')
            return True, f"File content:\n{content[:1000]}"  # Limit output
        
        except Exception as e:
            return False, f"Failed to read file: {str(e)}"
    
    def _organize_files(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Organize files by extension"""
        source_path = intent_data.get("source_path")
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would organize files in {source_path}"
        
        try:
            path = Path(source_path)
            
            if not path.is_dir():
                return False, "Source must be a directory"
            
            organized_count = 0
            for file in path.iterdir():
                if file.is_file():
                    ext = file.suffix[1:] if file.suffix else "no_extension"
                    target_dir = path / ext
                    target_dir.mkdir(exist_ok=True)
                    
                    shutil.move(str(file), str(target_dir / file.name))
                    organized_count += 1
            
            return True, f"Organized {organized_count} files"
        
        except Exception as e:
            return False, f"Failed to organize: {str(e)}"
    
    def search_files(self, directory: str, pattern: str) -> List[str]:
        """Search for files matching pattern"""
        try:
            path = Path(directory)
            matches = list(path.rglob(pattern))
            return [str(m) for m in matches]
        except Exception as e:
            logger.error(f"File search error: {e}")
            return []
    
    def _search_operation(self, intent_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Handle search operations"""
        query = intent_data.get("query", "")
        search_type = intent_data.get("search_type", "file")
        location = intent_data.get("location", ".")
        
        if not query:
            return False, "Search query is required"
        
        if self.dry_run_check(intent_data):
            return True, f"DRY RUN: Would search for '{query}'"
        
        try:
            if search_type == "file":
                results = self.search_files(location, f"*{query}*")
                if results:
                    result_summary = f"Found {len(results)} files:\n"
                    for result in results[:10]:  # Limit to 10 results
                        result_summary += f"📄 {result}\n"
                    if len(results) > 10:
                        result_summary += f"... and {len(results) - 10} more files"
                    return True, result_summary
                else:
                    return True, f"No files found matching '{query}'"
            else:
                return False, f"Unsupported search type: {search_type}"
        
        except Exception as e:
            return False, f"Search failed: {str(e)}"
